# deepface #1802: adding the SCRFD face detector (my PR)
- PR: https://github.com/serengil/deepface/pull/1802
- Issue: https://github.com/serengil/deepface/issues/1801

## What was asked (the gap)
A face recognition pipeline has two stages:
1. **Detector**: finds where the faces are (a box plus 5 landmarks: 2 eyes, nose, 2 mouth corners).
2. **Recognizer**: turns each aligned face into an embedding (a vector of numbers), so two faces can be compared.

InsightFace's `buffalo_l` pack contains a matched pair:
- `det_10g.onnx`, the SCRFD detector;
- `w600k_r50.onnx`, the recognizer.

My earlier PR #1439 added the recognizer to deepface as `Buffalo_L`, but deepface had no SCRFD detector. So users had to pair Buffalo_L with a different detector than the one it was built with.

## How SCRFD works, simply
1. **Letterbox the image to 640x640.** Resize it keeping the aspect ratio, then fill the leftover area with black pixels. Remember the scale factor, so boxes can be mapped back to the original image later.
2. **Normalise the pixels.** Compute `(pixel - 127.5) / 128` and convert BGR to RGB.
3. **Run the model.** It looks at the image at 3 grid sizes (strides 8, 16 and 32), which lets it catch small, medium and large faces. Every grid cell has 2 *anchors*, i.e. guesses.
4. **Read each anchor's outputs.** Each anchor gives:
   - a score, meaning "is there a face here?";
   - 4 distances, from the anchor's centre to the box's left, top, right and bottom edges, so `x1 = cx - d_left` and so on;
   - 10 offsets, giving the 5 landmarks relative to the anchor's centre.
5. **Filter and clean up.**
   - Keep anchors with score >= 0.5.
   - Run **NMS** (non-maximum suppression): many neighbouring anchors fire on the same face, so keep the best box and drop any box that overlaps it by more than 40%.
   - Divide by the scale factor to get back to original-image coordinates.

## The convention trap
Each library has its own idea of which eye is "left". deepface uses the **person's** point of view: `right_eye` is the eye on the left side of the image, and the tests check `left_eye.x > right_eye.x`. SCRFD lists landmarks from left to right as seen in the image, so its first landmark maps to `right_eye`.

## How I proved it was correct
- **Parity test.** I ran insightface's own `scrfd.py` and my code on 69 images, including tricky resized, portrait, tiny and blank ones. Both found the same number of faces (82), and the boxes and landmarks differed by exactly 0.0.
- **Verified the weights.** The download comes from a third-party mirror, so I checked that its sha256 is identical to the file inside insightface's official zip.
- **Checked a test failure before loosening it.** The new crop test failed at first. I didn't just relax the tolerance: I first confirmed that insightface's code gives the same output for that crop. So the shift comes from the model seeing the face at a different scale, not from a bug. Only then did I set the tolerance to 5% of the face size.
- **Compared against `main`.** Lint and mypy errors were identical on `main` (missing optional packages), so they weren't caused by my change.
- **Had an independent review.** A separate reviewer found no bugs. Following its suggestions, I added the non-square test and two README updates.

## Lessons
- **Good first features are often "the missing half of something".** The library already had half of a matched pair, so adding the other half has a clear purpose and an obvious design to copy.
- **Port, then prove.** The strongest evidence for a ported model is an exact match with the original implementation.
- **Before relaxing a test's tolerance, prove the difference isn't a bug.**

## Follow-up: the CI type check failed (2026-12-14)
- **What happened:** CI's `type-check` job runs `mypy deepface/` on Python 3.10 with **mypy 1.14.1** and numpy 2.2.6. It found 3 errors. Locally I had mypy 2.4.1, which judges the same code differently, so I never saw them.
- **The errors:** all three were one pattern, reusing a variable name for a value of a different type:
  - `centers` held a 2-D array, then got reassigned to an array whose shape mypy couldn't pin down;
  - `keep` was a numpy array inside the loop, then became a Python `list` from `nms()`;
  - `order` changed shape type in the NMS loop.
- **The fix:** give each value its own name (`grid`/`centers`, `kept`), or declare the type up front (`order: NDArray[Any]`). Behaviour didn't change: the comparison with insightface still shows a 0.0 difference, and all 11 tests pass.
- **Lesson:** "lint passes locally" means nothing unless you use **the CI's exact versions**. Read the workflow file (`.github/workflows/*.yml`), copy its pinned versions into a throwaway virtual environment (`uv venv --python 3.10`), and run the same command before pushing.
