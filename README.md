# Image Loading Benchmark: CPU vs GPU

Benchmark script to compare image loading performance between CPU and GPU.

## Installation

```bash
# Basic requirements
pip install opencv-python numpy
pip install pillow

# For GPU support (requires CUDA)
pip install cupy-cuda12x  # Replace 12x with your CUDA version (11x, 12x, etc.)
```

## Usage

### Basic Usage

```bash
python image_benchmark.py -i path/to/images
```

### Options

```bash
# CPU only (no GPU benchmark)
python image_benchmark.py -i images_folder --cpu-only

# Quiet mode (less verbose output)
python image_benchmark.py -i images_folder -q
```

## Example Output

```
🔍 Searching for images...
✓ Found 100 images

============================================================
🖥️  CPU Image Loading Benchmark
============================================================
  Loaded 10/100 images...
  Loaded 20/100 images...
  ...
✓ Loaded 100 images
⏱️  Total time: 2.3456 seconds
📊 Average time per image: 0.0235 seconds
🚀 Images per second: 42.65

============================================================
🎮 GPU Image Loading Benchmark
============================================================
  Loaded 10/100 images...
  Loaded 20/100 images...
  ...
✓ Loaded 100 images to GPU
⏱️  Total time: 0.8765 seconds
📊 Average time per image: 0.0088 seconds
🚀 Images per second: 114.09

============================================================
📊 Performance Comparison
============================================================

Images processed: 100

Metric               CPU             GPU             Speedup        
------------------------------------------------------------
Total time (s)       2.3456          0.8765          2.68x
Avg time (s)         0.023456        0.008765        2.68x
Images/sec           42.65           114.09          2.68x

============================================================
✓ GPU is 2.68x faster than CPU
============================================================
```

## What It Does

### CPU Benchmark
1. Loads all images using OpenCV (`cv2.imread`)
2. Stores images in system RAM
3. Times the entire process
4. Reports statistics

### GPU Benchmark
1. Loads images with OpenCV
2. Transfers each image to GPU memory using CuPy
3. Synchronizes GPU to ensure all transfers complete
4. Times the entire process
5. Reports statistics

### Comparison
- Shows side-by-side performance metrics
- Calculates speedup factor
- Highlights which approach is faster

## Requirements

- **Python 3.7+**
- **OpenCV** (`opencv-python`)
- **NumPy**
- **CuPy** (optional, for GPU support)
- **CUDA-capable GPU** (for GPU benchmarking)

## CUDA Installation

If you don't have CuPy installed:

```bash
# For CUDA 12.x
pip install cupy-cuda12x

# For CUDA 11.x
pip install cupy-cuda11x

# Check your CUDA version
nvidia-smi
```

## Notes

- The script automatically detects if GPU is available
- If CuPy is not installed, only CPU benchmark runs
- GPU benchmark includes CPU→GPU transfer time
- Supported formats: PNG, JPG, JPEG, BMP, TIFF
- Results may vary based on:
  - Image size and format
  - GPU model
  - Number of images
  - System RAM vs VRAM
