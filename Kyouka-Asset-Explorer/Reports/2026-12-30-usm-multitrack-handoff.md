# Kyouka USM multitrack audio

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: Local branch `fix/usm-multitrack-audio` based on `fe7f32c3ac72894070871730e6fb3963347df081`. In `src/files/movie_file.py`, MovieFile.convert now calls `src/files/usm_audio.py` before installing staged output. _extract_tracks streams @SFA payloads into temporary files. mix_usm_audio mixes up to 16 synchronous ADX stems with FFmpeg, limits peaks, copies the video and writes stereo AC3. Zero or single streams use the toolkit result. Existing MP4s require Overwrite. Unsupported multitrack formats raise an error.
- Test Focus: Use [the original measurements](2026-12-30-kyouka-usm-audio.md) to compare Gothic 521500601 and Spring 514400601 against all three stems and both endings against BGM. Verify FFmpeg 4.4 decoding, limiter timing, silent and single streams, malformed packets, cancellation, timeout, Skip, Overwrite and preservation of raw and prior output on failure.
- Remaining Chores: One in-memory syntax check passed for both files. Runtime conversion and audio sync unverified. Add regression coverage, run tests and lint, update owning docs and prepare source PR. Include the new module when staging.
