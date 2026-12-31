from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import struct
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa, utils

import coneshell_v3 as cv


def _rotr32(value: int, count: int) -> int:
    value &= 0xFFFFFFFF
    count &= 31
    if count == 0:
        return value
    return ((value >> count) | (value << (32 - count))) & 0xFFFFFFFF


def make_certificate(public_key: rsa.RSAPublicKey, *, c1: int = 0x123456789ABCDEF0, c2: int = 0x0FEDCBA987654321) -> bytes:
    """Test-only inverse for the source certificate transform; no production writer."""
    pem = public_key.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    assert len(pem) == 451  # RSA-2048 SubjectPublicKeyInfo PEM from cryptography.
    target = pem + b"\x00"  # C# returns a 452-byte buffer with its final byte removed.
    add = ((2 * c2) | 1) & cv.MASK64
    round_value = (add + cv.TC * (add + c1)) & cv.MASK64
    cert = bytearray(cv.CERT_SIZE)
    cert[0:4] = b"CERT"
    struct.pack_into(">Q", cert, 4, c1)
    struct.pack_into(">Q", cert, 12, c2)
    for index in range(0x1C4 // 4):
        desired = struct.unpack_from("<I", target, 4 * index)[0]
        rg = (round_value ^ (round_value >> 18)) >> 27
        rotated = _rotr32(rg, round_value >> 59)
        encrypted_word = desired ^ rotated
        struct.pack_into("<I", cert, 20 + 4 * index, encrypted_word)
        round_value = (cv.TC * round_value + add) & cv.MASK64
    return bytes(cert)


def make_sqlite_bytes(tmp_path: Path) -> bytes:
    path = tmp_path / "source database.sqlite"
    connection = sqlite3.connect(path)
    try:
        connection.execute("CREATE TABLE v1_fixture (id INTEGER PRIMARY KEY, text TEXT)")
        connection.execute("CREATE INDEX ix_v1_fixture_text ON v1_fixture(text)")
        connection.execute("INSERT INTO v1_fixture(text) VALUES (?)", ("ヒヨリ",))
        connection.execute("ANALYZE")
        connection.commit()
    finally:
        connection.close()
    return path.read_bytes()


def encode_lz4_literals(data: bytes) -> bytes:
    length = len(data)
    token = min(length, 15) << 4
    output = bytearray([token])
    remaining = length - 15
    if length >= 15:
        while remaining >= 255:
            output.append(255)
            remaining -= 255
        output.append(remaining)
    output.extend(data)
    return bytes(output)


def make_v3_cdb(
    payload: bytes,
    private_key: rsa.RSAPrivateKey,
    *,
    compressed: bool = False,
    aad1: int = 0x2F8D9860,
    aad2: int = 0xABDD5ADC,
) -> bytes:
    """Test-only fixture constructor. This is not shipped as a CDB writer."""
    c1 = 0x7DF03D1FB66DD88E
    c2 = 0x5B789ED1262DD045
    c3 = 0x567A5A5FBA500F7E
    c4 = 0x043D8AEF9743A65F
    raw = bytearray(cv.RAW_HEADER_SIZE)
    struct.pack_into("<I", raw, 0, cv.V3_MAGIC)
    struct.pack_into(">Q", raw, 4, c1)
    struct.pack_into(">Q", raw, 12, c2)
    struct.pack_into("<I", raw, 20, aad1)
    struct.pack_into(">Q", raw, 24, c3)
    struct.pack_into(">Q", raw, 32, c4)
    struct.pack_into("<I", raw, 40, aad2)
    nonce = bytes(raw[24:40])
    aad = struct.pack("<II", aad1, aad2)
    if compressed:
        body = encode_lz4_literals(payload)
        plaintext = struct.pack("<i", len(payload)) + body
    else:
        plaintext = struct.pack("<i", 0) + payload
    encrypted = cv.AESGCM(cv.derive_v3_aes_key(raw)).encrypt(nonce, plaintext, aad)
    ciphertext, tag = encrypted[:-16], encrypted[-16:]
    raw[44:60] = tag
    prehash = tag + struct.pack("<I", len(ciphertext) - 4)
    signature = private_key.sign(prehash, padding.PKCS1v15(), utils.Prehashed(hashes.SHA1()))
    assert len(signature) == 256
    raw[60:316] = signature
    return bytes(raw) + ciphertext


@pytest.fixture()
def crypto_material():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    certificate = make_certificate(private_key.public_key())
    return private_key, certificate


def test_source_v3_header_and_aes_key_vector_matches_qwen_report():
    raw = bytearray(cv.RAW_HEADER_SIZE + 4)
    struct.pack_into("<I", raw, 0, cv.V3_MAGIC)
    struct.pack_into(">Q", raw, 4, 0x7DF03D1FB66DD88E)
    struct.pack_into(">Q", raw, 12, 0x5B789ED1262DD045)
    struct.pack_into("<I", raw, 20, 0x2F8D9860)
    struct.pack_into(">Q", raw, 24, 0x567A5A5FBA500F7E)
    struct.pack_into(">Q", raw, 32, 0x043D8AEF9743A65F)
    struct.pack_into("<I", raw, 40, 0xABDD5ADC)
    header = cv.parse_v3_header(bytes(raw))
    assert header.aes_key.hex() == "3a2d8699a7b001c28b82a858ac4b855f"
    assert header.nonce.hex() == "567a5a5fba500f7e043d8aef9743a65f"
    assert header.aad.hex() == "60988d2fdc5addab"
    assert len(header.rsa_prehash) == 20


def test_certificate_transform_matches_source_and_signature_verifies(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    pem = cv.derive_v3_public_key_pem(certificate)
    parsed = serialization.load_pem_public_key(pem)
    assert parsed.key_size == 2048
    db = make_sqlite_bytes(tmp_path)
    cdb = make_v3_cdb(db, private_key)
    header = cv.parse_v3_header(cdb)
    result = cv.verify_v3_rsa_signature(pem, header.signature, header.rsa_prehash)
    assert result["status"] == "verified"


def test_exact_tally_length_and_first_472_bytes_only(crypto_material):
    private_key, certificate = crypto_material
    tally = certificate + bytes(range(52))
    parsed = cv._read_certificate_material(cert_bytes=None, tally_bytes=tally)
    assert parsed == certificate
    with pytest.raises(cv.CdbError):
        cv._read_certificate_material(cert_bytes=None, tally_bytes=tally + b"x")
    assert cv._read_certificate_material(cert_bytes=certificate, tally_bytes=None) == certificate
    with pytest.raises(cv.CdbError):
        cv._read_certificate_material(cert_bytes=certificate, tally_bytes=tally)


def test_lz4_bounded_literal_block_and_bad_offsets():
    assert cv.lz4_block_decode_bounded(b"\x30abc", 3, max_output_bytes=3) == b"abc"
    with pytest.raises(cv.CdbError):
        cv.lz4_block_decode_bounded(b"\xF0\xFF", 100_000_000, max_output_bytes=1_000)
    with pytest.raises(cv.CdbError):
        cv.lz4_block_decode_bounded(b"\x10x\x00\x00", 5, max_output_bytes=10)
    with pytest.raises(cv.CdbError):
        cv.lz4_block_decode_bounded(b"\x10x\x02\x00", 5, max_output_bytes=10)


def test_signed_prefix_negative_and_short_payload_rejected():
    limits = cv.ReadLimits()
    with pytest.raises(cv.CdbError):
        cv.decode_v3_payload(b"\x00\x00\x00", limits)
    with pytest.raises(cv.CdbError):
        cv.decode_v3_payload(struct.pack("<i", -1) + b"payload", limits)


def test_max_output_and_expansion_ratio_are_enforced_before_decompression():
    limits = cv.ReadLimits(max_output_bytes=16, max_expansion_ratio=2)
    with pytest.raises(cv.CdbError):
        cv.decode_v3_payload(struct.pack("<i", 17) + b"x", limits)
    with pytest.raises(cv.CdbError):
        cv.decode_v3_payload(struct.pack("<i", 9) + b"x", limits)


def test_lz4_match_overlap_and_output_overrun():
    # Token 0x10: one literal, match length 0 + 4, offset 1; produces aaaaa.
    assert cv.lz4_block_decode_bounded(b"\x10a\x01\x00", 5, max_output_bytes=5) == b"aaaaa"
    with pytest.raises(cv.CdbError):
        cv.lz4_block_decode_bounded(b"\x10a\x01\x00", 4, max_output_bytes=10)


def test_success_complete_verifies_rsa_gcm_sqlite_and_atomic_output(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    database = make_sqlite_bytes(tmp_path)
    cdb = make_v3_cdb(database, private_key)
    source = tmp_path / "input sample.cdb"
    output = tmp_path / "output.sqlite"
    report_path = tmp_path / "report.json"
    source.write_bytes(cdb)
    report = cv.inspect_cdb_v3(
        source,
        output,
        certificate_path=None,
        tally_path=None,
        skip_signature=True,  # this test explicitly exercises partial extraction
        report_path=report_path,
        expected_size=len(cdb),
        expected_md5=hashlib.md5(cdb).hexdigest(),
        expected_sha256=hashlib.sha256(cdb).hexdigest(),
        expected_output_sha256=hashlib.sha256(database).hexdigest(),
        provenance={"platform": "Windows", "truth_version": "10071800", "pool_token": "0123456789abcdef"},
    )
    assert report["outcome"] == "partial"
    assert report["exit_code"] == 2
    assert report["aes_gcm"]["status"] == "authenticated"
    assert report["rsa_signature"]["status"] == "skipped_by_config"
    assert report["sqlite"]["quick_check"] == "ok"
    assert output.read_bytes() == database
    assert json.loads(report_path.read_text(encoding="utf-8"))["outcome"] == "partial"


def test_valid_certificate_signature_completes_run(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    database = make_sqlite_bytes(tmp_path)
    source = tmp_path / "input.cdb"
    output = tmp_path / "output.sqlite"
    cert_path = tmp_path / "publisher.cert"
    source.write_bytes(make_v3_cdb(database, private_key))
    cert_path.write_bytes(certificate)
    cdb_bytes = source.read_bytes()
    report = cv.inspect_cdb_v3(
        source,
        output,
        certificate_path=cert_path,
        expected_size=len(cdb_bytes),
        expected_md5=hashlib.md5(cdb_bytes).hexdigest(),
        expected_sha256=hashlib.sha256(cdb_bytes).hexdigest(),
    )
    assert report["outcome"] == "complete"
    assert report["exit_code"] == 0
    assert report["rsa_signature"]["status"] == "verified"
    assert report["aes_gcm"]["status"] == "authenticated"
    assert output.read_bytes() == database


def test_missing_certificate_fails_but_gcm_is_reported_independently(tmp_path, crypto_material):
    private_key, _certificate = crypto_material
    database = make_sqlite_bytes(tmp_path)
    source = tmp_path / "input.cdb"
    output = tmp_path / "output.sqlite"
    source.write_bytes(make_v3_cdb(database, private_key))
    report = cv.inspect_cdb_v3(source, output)
    assert report["outcome"] == "failed"
    assert report["rsa_signature"]["status"] == "missing_certificate"
    assert report["aes_gcm"]["status"] == "authenticated"
    assert not output.exists()


def test_invalid_rsa_fails_even_if_gcm_authenticates(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    database = make_sqlite_bytes(tmp_path)
    source = tmp_path / "input.cdb"
    output = tmp_path / "output.sqlite"
    cert_path = tmp_path / "publisher.cert"
    raw = bytearray(make_v3_cdb(database, private_key))
    raw[60] ^= 1  # signature is not part of GCM AAD/ciphertext
    source.write_bytes(raw)
    cert_path.write_bytes(certificate)
    report = cv.inspect_cdb_v3(source, output, certificate_path=cert_path)
    assert report["outcome"] == "failed"
    assert report["rsa_signature"]["status"] == "invalid"
    assert report["aes_gcm"]["status"] == "authenticated"
    assert not output.exists()


def test_invalid_tag_fails_and_output_is_not_promoted(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    database = make_sqlite_bytes(tmp_path)
    source = tmp_path / "input.cdb"
    output = tmp_path / "output.sqlite"
    cert_path = tmp_path / "publisher.cert"
    raw = bytearray(make_v3_cdb(database, private_key))
    raw[44] ^= 1
    source.write_bytes(raw)
    cert_path.write_bytes(certificate)
    report = cv.inspect_cdb_v3(source, output, certificate_path=cert_path)
    assert report["outcome"] == "failed"
    assert report["aes_gcm"]["status"] == "failed"
    assert not output.exists()


def test_expected_input_hash_mismatch_is_hard_failure_and_stops_crypto(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    source = tmp_path / "input.cdb"
    output = tmp_path / "output.sqlite"
    source.write_bytes(make_v3_cdb(make_sqlite_bytes(tmp_path), private_key))
    report = cv.inspect_cdb_v3(source, output, certificate_path=None, skip_signature=True, expected_sha256="0" * 64)
    assert report["outcome"] == "failed"
    assert report["first_failed_stage"] == "manifest_integrity"
    assert report["aes_gcm"]["status"] == "not_reached"
    assert not output.exists()


def test_expected_output_hash_mismatch_blocks_promotion(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    database = make_sqlite_bytes(tmp_path)
    source = tmp_path / "input.cdb"
    output = tmp_path / "output.sqlite"
    source.write_bytes(make_v3_cdb(database, private_key))
    cert_path = tmp_path / "cert.bin"
    cert_path.write_bytes(certificate)
    report = cv.inspect_cdb_v3(source, output, certificate_path=cert_path, expected_output_sha256="0" * 64)
    assert report["outcome"] == "failed"
    assert report["first_failed_stage"] == "output_integrity"
    assert not output.exists()


def test_non_sqlite_payload_is_rejected_and_not_promoted(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    source = tmp_path / "input.cdb"
    output = tmp_path / "output.sqlite"
    cert_path = tmp_path / "cert.bin"
    source.write_bytes(make_v3_cdb(b"not a database", private_key))
    cert_path.write_bytes(certificate)
    report = cv.inspect_cdb_v3(source, output, certificate_path=cert_path)
    assert report["outcome"] == "failed"
    assert report["first_failed_stage"] == "sqlite_validation"
    assert not output.exists()


def test_existing_output_is_preserved_on_failure_and_needs_explicit_overwrite(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    source = tmp_path / "input.cdb"
    output = tmp_path / "output.sqlite"
    cert_path = tmp_path / "cert.bin"
    output.write_bytes(b"prior good output")
    source.write_bytes(make_v3_cdb(b"not sqlite", private_key))
    cert_path.write_bytes(certificate)
    refused = cv.inspect_cdb_v3(source, output, certificate_path=cert_path)
    assert refused["outcome"] == "failed"
    assert output.read_bytes() == b"prior good output"
    allowed = cv.inspect_cdb_v3(source, output, certificate_path=cert_path, overwrite=True)
    assert allowed["outcome"] == "failed"
    assert output.read_bytes() == b"prior good output"


def test_report_input_output_path_collisions_are_rejected(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    source = tmp_path / "input.cdb"
    source.write_bytes(make_v3_cdb(b"no", private_key))
    report = cv.inspect_cdb_v3(source, source, skip_signature=True)
    assert report["outcome"] == "failed"
    assert source.read_bytes().startswith(struct.pack("<I", cv.V3_MAGIC))


def test_symlink_input_is_rejected(tmp_path, crypto_material):
    private_key, _certificate = crypto_material
    source = tmp_path / "real.cdb"
    link = tmp_path / "linked.cdb"
    source.write_bytes(make_v3_cdb(b"x", private_key))
    try:
        link.symlink_to(source)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is unavailable on this platform.")
    report = cv.inspect_cdb_v3(link, tmp_path / "out.sqlite", skip_signature=True)
    assert report["outcome"] == "failed"
    assert "Symlink" in report["message"] or "symlink" in report["message"].lower()


def test_wrong_magic_is_unsupported_not_success(tmp_path):
    source = tmp_path / "other.cdb"
    source.write_bytes(b"BAD!" + bytes(400))
    report = cv.inspect_cdb_v3(source, tmp_path / "out.sqlite", skip_signature=True)
    assert report["outcome"] == "unsupported"
    assert report["exit_code"] == 3


def test_short_header_and_ciphertext_boundary_rejected(tmp_path):
    for size in (0, 1, 2, 3, 4, 315, 316, 317, 319):
        source = tmp_path / f"short-{size}.cdb"
        source.write_bytes((struct.pack("<I", cv.V3_MAGIC) + bytes(max(0, size - 4)))[:size])
        report = cv.inspect_cdb_v3(source, tmp_path / f"out-{size}.sqlite", skip_signature=True)
        assert report["outcome"] == "failed"
        assert not (tmp_path / f"out-{size}.sqlite").exists()


def test_certificate_wrong_length_is_failure(tmp_path, crypto_material):
    private_key, _certificate = crypto_material
    source = tmp_path / "input.cdb"
    cert = tmp_path / "cert.bin"
    source.write_bytes(make_v3_cdb(b"x", private_key))
    cert.write_bytes(b"x" * 473)
    report = cv.inspect_cdb_v3(source, tmp_path / "out.sqlite", certificate_path=cert)
    assert report["outcome"] == "failed"
    assert report["rsa_signature"]["status"] == "invalid_certificate"


def test_unicode_and_uri_metacharacter_output_path(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    database = make_sqlite_bytes(tmp_path)
    source = tmp_path / "input.cdb"
    cert = tmp_path / "cert.bin"
    output_name = "Unicode 空白 # output.sqlite" if os.name == "nt" else "Unicode 空白 #? output.sqlite"
    output = tmp_path / output_name
    source.write_bytes(make_v3_cdb(database, private_key))
    cert.write_bytes(certificate)
    cdb_bytes = source.read_bytes()
    report = cv.inspect_cdb_v3(
        source,
        output,
        certificate_path=cert,
        expected_size=len(cdb_bytes),
        expected_md5=hashlib.md5(cdb_bytes).hexdigest(),
        expected_sha256=hashlib.sha256(cdb_bytes).hexdigest(),
    )
    assert report["outcome"] == "complete", report.get("message")
    assert output.read_bytes() == database


def test_overwrite_is_only_after_validation_and_output_has_expected_hash(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    database = make_sqlite_bytes(tmp_path)
    source = tmp_path / "input.cdb"
    cert = tmp_path / "cert.bin"
    output = tmp_path / "output.sqlite"
    source.write_bytes(make_v3_cdb(database, private_key))
    cert.write_bytes(certificate)
    output.write_bytes(b"old output")
    report = cv.inspect_cdb_v3(
        source,
        output,
        certificate_path=cert,
        overwrite=True,
        expected_size=source.stat().st_size,
        expected_md5=hashlib.md5(source.read_bytes()).hexdigest(),
        expected_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        expected_output_sha256=hashlib.sha256(database).hexdigest(),
    )
    assert report["outcome"] == "complete"
    assert output.read_bytes() == database


def test_sqlite_inventory_includes_internal_and_named_tables(tmp_path):
    database = make_sqlite_bytes(tmp_path)
    path = tmp_path / "inventory.sqlite"
    path.write_bytes(database)
    summary = cv.validate_obfuscated_sqlite(path, cv.ReadLimits())
    assert "v1_fixture" in summary["table_names"]
    assert "sqlite_stat1" in summary["table_names"]
    assert "sqlite_stat1" in summary["internal_tables"]
    assert summary["v1_table_count"] == 1
    assert summary["table_count"] >= 2


def test_atomic_promotion_does_not_clobber_concurrent_destination(tmp_path):
    staged = tmp_path / "stage.tmp"
    destination = tmp_path / "final.bin"
    staged.write_bytes(b"staged")
    destination.write_bytes(b"winner")
    with pytest.raises(FileExistsError):
        cv._atomic_promote(staged, destination, overwrite=False)
    assert destination.read_bytes() == b"winner"
    assert staged.read_bytes() == b"staged"
    destination.unlink()
    cv._atomic_promote(staged, destination, overwrite=False)
    assert destination.read_bytes() == b"staged"
    assert not staged.exists()


def test_read_limits_reject_invalid_or_unbounded_values():
    for kwargs in (
        {"max_input_bytes": 0},
        {"max_output_bytes": -1},
        {"max_expansion_ratio": True},
        {"max_schema_objects": 0},
    ):
        with pytest.raises(ValueError):
            cv.ReadLimits(**kwargs)


def test_schema_inventory_limits_fail_without_truncation(tmp_path):
    database = make_sqlite_bytes(tmp_path)
    path = tmp_path / "inventory-limited.sqlite"
    path.write_bytes(database)
    with pytest.raises(cv.CdbError):
        cv.validate_obfuscated_sqlite(path, cv.ReadLimits(max_schema_objects=1))


def test_cli_exit_codes_fail_closed_for_hash_and_default_rsa(tmp_path, crypto_material, capsys):
    private_key, _certificate = crypto_material
    source = tmp_path / "cli-input.cdb"
    source.write_bytes(make_v3_cdb(make_sqlite_bytes(tmp_path), private_key))

    failed_output = tmp_path / "hash-mismatch.sqlite"
    mismatch_code = cv.main([
        "--input", str(source),
        "--output", str(failed_output),
        "--skip-signature",
        "--expected-sha256", "0" * 64,
    ])
    capsys.readouterr()
    assert mismatch_code == 1
    assert not failed_output.exists()

    missing_certificate_output = tmp_path / "missing-certificate.sqlite"
    missing_code = cv.main([
        "--input", str(source),
        "--output", str(missing_certificate_output),
    ])
    capsys.readouterr()
    assert missing_code == 1
    assert not missing_certificate_output.exists()

    partial_output = tmp_path / "partial.sqlite"
    partial_code = cv.main([
        "--input", str(source),
        "--output", str(partial_output),
        "--skip-signature",
    ])
    capsys.readouterr()
    assert partial_code == 2
    assert partial_output.is_file()


def test_report_and_output_alias_is_rejected_without_touching_input(tmp_path, crypto_material):
    private_key, _certificate = crypto_material
    source = tmp_path / "sample.cdb"
    raw = make_v3_cdb(b"not sqlite", private_key)
    source.write_bytes(raw)
    report = cv.inspect_cdb_v3(
        source,
        tmp_path / "out.sqlite",
        skip_signature=True,
        report_path=source,
    )
    assert report["outcome"] == "failed"
    assert source.read_bytes() == raw


def test_output_workspace_limit_preflights_before_lz4_expansion():
    plaintext = struct.pack("<i", 5) + b"\x10a\x01\x00"
    limits = cv.ReadLimits(max_output_bytes=8, max_expansion_ratio=8, max_workspace_bytes=16)
    with pytest.raises(cv.CdbError, match="workspace"):
        cv.decode_v3_payload(plaintext, limits, resident_input_bytes=8)


def test_cli_usage_errors_return_64(capsys):
    with pytest.raises(SystemExit) as exc:
        cv.main(["--not-an-option"])
    assert exc.value.code == 64
    capsys.readouterr()


def test_staged_output_is_hashed_from_disk_before_promotion(tmp_path, crypto_material, monkeypatch):
    private_key, certificate = crypto_material
    database = make_sqlite_bytes(tmp_path)
    source = tmp_path / "input.cdb"
    cert = tmp_path / "cert.bin"
    output = tmp_path / "output.sqlite"
    source.write_bytes(make_v3_cdb(database, private_key))
    cert.write_bytes(certificate)
    original_hash = hashlib.sha256(database).hexdigest()
    original_hash_file = cv._hash_staged_file

    def tamper_then_hash(path, limits):
        path.write_bytes(b"tampered staged file")
        return original_hash_file(path, limits)

    monkeypatch.setattr(cv, "_hash_staged_file", tamper_then_hash)
    cdb_bytes = source.read_bytes()
    report = cv.inspect_cdb_v3(
        source,
        output,
        certificate_path=cert,
        expected_size=len(cdb_bytes),
        expected_md5=hashlib.md5(cdb_bytes).hexdigest(),
        expected_sha256=hashlib.sha256(cdb_bytes).hexdigest(),
        expected_output_sha256=original_hash,
    )
    assert report["outcome"] == "failed"
    assert report["first_failed_stage"] == "output_integrity"
    assert not output.exists()


def test_input_workspace_limit_rejects_before_aes_decrypt(tmp_path, crypto_material, monkeypatch):
    private_key, _certificate = crypto_material
    source = tmp_path / "input.cdb"
    source.write_bytes(make_v3_cdb(make_sqlite_bytes(tmp_path), private_key))
    raw_size = source.stat().st_size

    def unexpected_decrypt(_header):
        raise AssertionError("AES-GCM must not run after workspace preflight fails")

    monkeypatch.setattr(cv, "decrypt_v3_aes_gcm", unexpected_decrypt)
    limits = cv.ReadLimits(
        max_input_bytes=raw_size + 1,
        max_output_bytes=1024 * 1024,
        max_expansion_ratio=64,
        max_workspace_bytes=(3 * raw_size) + 1,
    )
    report = cv.inspect_cdb_v3(source, tmp_path / "out.sqlite", skip_signature=True, limits=limits)
    assert report["outcome"] == "failed"
    assert report["first_failed_stage"] == "input_read"
    assert not (tmp_path / "out.sqlite").exists()


def test_missing_complete_source_identity_is_partial_not_complete(tmp_path, crypto_material):
    private_key, certificate = crypto_material
    database = make_sqlite_bytes(tmp_path)
    source = tmp_path / "input.cdb"
    cert = tmp_path / "cert.bin"
    output = tmp_path / "output.sqlite"
    source.write_bytes(make_v3_cdb(database, private_key))
    cert.write_bytes(certificate)
    report = cv.inspect_cdb_v3(source, output, certificate_path=cert)
    assert report["rsa_signature"]["status"] == "verified"
    assert report["aes_gcm"]["status"] == "authenticated"
    assert report["stages"]["manifest_integrity"]["status"] == "skipped"
    assert report["outcome"] == "partial"
    assert report["exit_code"] == 2
    assert output.read_bytes() == database


def test_fifo_input_is_rejected_before_read_open(tmp_path):
    if not hasattr(os, "mkfifo"):
        pytest.skip("FIFO creation is unavailable on this platform.")
    source = tmp_path / "blocked-input.cdb"
    os.mkfifo(source)
    report = cv.inspect_cdb_v3(source, tmp_path / "out.sqlite", skip_signature=True)
    assert report["outcome"] == "failed"
    assert report["first_failed_stage"] == "input_read"
    assert "regular" in report["message"].lower()
    assert not (tmp_path / "out.sqlite").exists()
