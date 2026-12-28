# Project record and evaluation protocol

**Original title**  
智慧安防——基于图像修复超分辨率的人脸识别监控

## Undergraduate scope

I led the project, took primary responsibility for the algorithm work and presented the midterm review. The project investigated how restoration and super-resolution could help when camera imagery lacked detail. Team contributions included backend deployment and visual design.

The midterm materials describe a detection prototype, a video interface and a database. The archive contains two identical copies of the GFPGAN inference script, plus a clean-model checkpoint. The script defaults to the clean architecture, a channel multiplier of 2 and a 2× output scale. These are configuration details. The archive does not establish a quantitative gain in recognition accuracy.

The project used existing restoration research. See [GFPGAN](https://github.com/xinntao/GFPGAN) for the upstream method. Original face imagery, video, server configuration, team documents, pretrained weights and third-party code are excluded.

## Public follow-up · December 2026

This AI-assisted implementation tests a narrower question with known ground truth. No archived weights were executed.

1. Generate a slanted edge, a radial frequency pattern and a smooth texture, each 192 × 192 pixels with intensities from 0 to 255.
2. Average non-overlapping 2 × 2 or 4 × 4 pixel blocks. Add Gaussian noise with standard deviation 0, 4 or 12 and clip to the valid range.
3. For each chart and scale, use one noise-free input and five seeds at each nonzero noise level. The same noise realization is rescaled across nonzero levels and shared by every method. Each method sees 3 × 2 × (1 + 5 + 5) = 66 inputs.
4. Initialize iterative back-projection from bicubic interpolation. Downsample the estimate, subtract it from the observation, upsample the residual with bicubic interpolation, add 0.8 times that correction and clip. Repeat four times.

## Reading the metrics

- **Consistency MAE** measures the mean absolute deviation after downsampling the output back to the observation size. It rewards agreement with the measurement, including noise.
- **PSNR** uses the clean full-resolution target and a peak of 255. Summary values are arithmetic means of per-image dB values.
- **Tile SSIM** averages local similarity over disjoint 8 × 8 tiles using population moments and constants (0.01 × 255)² and (0.03 × 255)². This differs from sliding Gaussian-window SSIM.

The clean condition averages three targets. Each noisy condition averages fifteen target–seed pairs. Differences in the README use unrounded means. The test chart distribution is deliberately limited. A model validated here would still need separate evaluation on a permitted, representative dataset.

## Next question

Can a stopping rule based on estimated noise avoid overfitting the input? Compare iteration counts on a separate validation set before evaluating on held-out targets.
