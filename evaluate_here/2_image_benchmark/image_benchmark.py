#!/usr/bin/env python3
"""
Image Loading Benchmark: CPU vs GPU
Compares image reading performance between CPU and GPU processing.
"""

import os
import time
import argparse
import sys
from pathlib import Path

# CPU libraries
import cv2
import numpy as np

# GPU libraries
try:
    import cupy as cp
    GPU_AVAILABLE = True
except ImportError:
    GPU_AVAILABLE = False
    print("⚠️  Warning: CuPy not installed. GPU benchmarking will be unavailable.")
    print("   Install with: pip install cupy-cuda12x (replace 12x with your CUDA version)")


def find_images(input_folder):
    """Find all image files in the input folder."""
    supported_formats = ('.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif')
    image_paths = []
    
    for ext in supported_formats:
        image_paths.extend(Path(input_folder).glob(f'*{ext}'))
        image_paths.extend(Path(input_folder).glob(f'*{ext.upper()}'))
    
    return sorted(image_paths)


def benchmark_cpu_loading(image_paths, verbose=True):
    """Benchmark image loading using CPU (OpenCV)."""
    if verbose:
        print("\n" + "="*60)
        print("🖥️  CPU Image Loading Benchmark")
        print("="*60)
    
    images = []
    start_time = time.time()
    
    for i, img_path in enumerate(image_paths):
        img = cv2.imread(str(img_path))
        if img is None:
            if verbose:
                print(f"  ⚠️  Failed to load: {img_path.name}")
            continue
        images.append(img)
        
        if verbose and (i + 1) % 10 == 0:
            print(f"  Loaded {i + 1}/{len(image_paths)} images...")
    
    end_time = time.time()
    elapsed = end_time - start_time
    
    if verbose:
        print(f"\n✓ Loaded {len(images)} images")
        print(f"⏱️  Total time: {elapsed:.4f} seconds")
        print(f"📊 Average time per image: {elapsed/len(images):.4f} seconds")
        print(f"🚀 Images per second: {len(images)/elapsed:.2f}")
    
    return {
        'images': images,
        'count': len(images),
        'total_time': elapsed,
        'avg_time': elapsed / len(images) if images else 0,
        'images_per_sec': len(images) / elapsed if elapsed > 0 else 0
    }


def benchmark_gpu_loading(image_paths, verbose=True):
    """Benchmark image loading with GPU acceleration (CuPy)."""
    if not GPU_AVAILABLE:
        print("\n❌ GPU benchmarking unavailable - CuPy not installed")
        return None
    
    if verbose:
        print("\n" + "="*60)
        print("🎮 GPU Image Loading Benchmark")
        print("="*60)
    
    gpu_images = []
    start_time = time.time()
    
    for i, img_path in enumerate(image_paths):
        # Load image with CPU first
        img_cpu = cv2.imread(str(img_path))
        if img_cpu is None:
            if verbose:
                print(f"  ⚠️  Failed to load: {img_path.name}")
            continue
        
        # Transfer to GPU
        img_gpu = cp.asarray(img_cpu)
        gpu_images.append(img_gpu)
        
        if verbose and (i + 1) % 10 == 0:
            print(f"  Loaded {i + 1}/{len(image_paths)} images...")
    
    # Ensure all GPU operations are complete
    cp.cuda.Stream.null.synchronize()
    
    end_time = time.time()
    elapsed = end_time - start_time
    
    if verbose:
        print(f"\n✓ Loaded {len(gpu_images)} images to GPU")
        print(f"⏱️  Total time: {elapsed:.4f} seconds")
        print(f"📊 Average time per image: {elapsed/len(gpu_images):.4f} seconds")
        print(f"🚀 Images per second: {len(gpu_images)/elapsed:.2f}")
    
    return {
        'images': gpu_images,
        'count': len(gpu_images),
        'total_time': elapsed,
        'avg_time': elapsed / len(gpu_images) if gpu_images else 0,
        'images_per_sec': len(gpu_images) / elapsed if elapsed > 0 else 0
    }


def print_comparison(cpu_stats, gpu_stats):
    """Print comparison between CPU and GPU results."""
    print("\n" + "="*60)
    print("📊 Performance Comparison")
    print("="*60)
    
    print(f"\nImages processed: {cpu_stats['count']}")
    print("\n{:<20} {:<15} {:<15} {:<15}".format(
        "Metric", "CPU", "GPU", "Speedup"
    ))
    print("-" * 60)
    
    # Total time
    speedup_total = cpu_stats['total_time'] / gpu_stats['total_time'] if gpu_stats['total_time'] > 0 else 0
    print("{:<20} {:<15.4f} {:<15.4f} {:<15.2f}x".format(
        "Total time (s)",
        cpu_stats['total_time'],
        gpu_stats['total_time'],
        speedup_total
    ))
    
    # Average time
    speedup_avg = cpu_stats['avg_time'] / gpu_stats['avg_time'] if gpu_stats['avg_time'] > 0 else 0
    print("{:<20} {:<15.6f} {:<15.6f} {:<15.2f}x".format(
        "Avg time (s)",
        cpu_stats['avg_time'],
        gpu_stats['avg_time'],
        speedup_avg
    ))
    
    # Images per second
    speedup_ips = gpu_stats['images_per_sec'] / cpu_stats['images_per_sec'] if cpu_stats['images_per_sec'] > 0 else 0
    print("{:<20} {:<15.2f} {:<15.2f} {:<15.2f}x".format(
        "Images/sec",
        cpu_stats['images_per_sec'],
        gpu_stats['images_per_sec'],
        speedup_ips
    ))
    
    print("\n" + "="*60)
    if speedup_total > 1:
        print(f"✓ GPU is {speedup_total:.2f}x faster than CPU")
    else:
        print(f"⚠️  CPU is {1/speedup_total:.2f}x faster than GPU")
    print("="*60)


def main():
    parser = argparse.ArgumentParser(
        description='Benchmark image loading: CPU vs GPU',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Benchmark images in a folder
  python image_benchmark.py -i images_folder
  
  # Run only CPU benchmark
  python image_benchmark.py -i images_folder --cpu-only
  
  # Quiet mode (less output)
  python image_benchmark.py -i images_folder -q
        '''
    )
    
    parser.add_argument('-i', '--input', required=True,
                       help='Input folder containing images')
    parser.add_argument('--cpu-only', action='store_true',
                       help='Run only CPU benchmark')
    parser.add_argument('-q', '--quiet', action='store_true',
                       help='Reduce output verbosity')
    
    args = parser.parse_args()
    
    # Validate input
    if not os.path.exists(args.input):
        print(f"❌ Error: Input folder '{args.input}' does not exist")
        sys.exit(1)
    
    if not os.path.isdir(args.input):
        print(f"❌ Error: '{args.input}' is not a directory")
        sys.exit(1)
    
    # Find images
    print("🔍 Searching for images...")
    image_paths = find_images(args.input)
    
    if not image_paths:
        print(f"❌ No images found in '{args.input}'")
        sys.exit(1)
    
    print(f"✓ Found {len(image_paths)} images\n")
    
    # Run CPU benchmark
    cpu_stats = benchmark_cpu_loading(image_paths, verbose=not args.quiet)
    
    # Run GPU benchmark
    if not args.cpu_only:
        if GPU_AVAILABLE:
            gpu_stats = benchmark_gpu_loading(image_paths, verbose=not args.quiet)
            
            if gpu_stats:
                print_comparison(cpu_stats, gpu_stats)
        else:
            print("\n⚠️  Skipping GPU benchmark (CuPy not available)")
            print("   Install with: pip install cupy-cuda12x")
    else:
        print("\n✓ CPU-only mode - GPU benchmark skipped")


if __name__ == "__main__":
    main()
