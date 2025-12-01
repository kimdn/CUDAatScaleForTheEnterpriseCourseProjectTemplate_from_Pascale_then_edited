#!/usr/bin/env python3
"""
Image Augmentation CLI Tool
Generate multiple variations of images from the command line.
"""

from PIL import Image, ImageEnhance, ImageFilter
import os
import random
import argparse
import sys


def save_image_with_size_limit(img, output_path, max_size_mb=1.0):
    """
    Save image ensuring file size is under the specified limit.
    Uses JPEG format with quality adjustment or resizing if needed.
    
    Args:
        img: PIL Image object
        output_path: Output file path
        max_size_mb: Maximum file size in megabytes (default: 1.0)
    
    Returns:
        Final file size in MB
    """
    max_size_bytes = max_size_mb * 1024 * 1024
    
    # Convert to RGB if necessary (for JPEG compatibility)
    if img.mode in ('RGBA', 'LA', 'P'):
        rgb_img = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
        img = rgb_img
    
    # Try saving with decreasing quality
    quality = 95
    while quality >= 60:
        img.save(output_path, 'JPEG', quality=quality, optimize=True)
        file_size = os.path.getsize(output_path)
        
        if file_size <= max_size_bytes:
            return file_size / (1024 * 1024)
        
        quality -= 5
    
    # If still too large, resize the image
    resize_factor = 0.9
    resized = img.copy()
    
    while True:
        new_width = int(resized.width * resize_factor)
        new_height = int(resized.height * resize_factor)
        resized = img.resize((new_width, new_height), Image.LANCZOS)
        
        resized.save(output_path, 'JPEG', quality=85, optimize=True)
        file_size = os.path.getsize(output_path)
        
        if file_size <= max_size_bytes or new_width < 100:
            return file_size / (1024 * 1024)
        
        resize_factor *= 0.9


def augment_image(input_path, output_dir, num_variations=10, max_size_mb=1.0):
    """Generate multiple variations of an input image."""
    os.makedirs(output_dir, exist_ok=True)
    
    img = Image.open(input_path)
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    
    # Save original (with size limit)
    original_path = os.path.join(output_dir, f"{base_name}_original.jpg")
    original_size = save_image_with_size_limit(img, original_path, max_size_mb)
    
    print(f"Generating {num_variations} variations of {input_path}...")
    print(f"  Max file size: {max_size_mb} MB")
    
    for i in range(num_variations):
        augmented = img.copy()
        transformations = []
        
        # Random rotation
        if random.random() > 0.5:
            angle = random.uniform(-30, 30)
            augmented = augmented.rotate(angle, fillcolor='white')
            transformations.append(f"rot{int(angle)}")
        
        # Random flip
        if random.random() > 0.5:
            if random.random() > 0.5:
                augmented = augmented.transpose(Image.FLIP_LEFT_RIGHT)
                transformations.append("flipH")
            else:
                augmented = augmented.transpose(Image.FLIP_TOP_BOTTOM)
                transformations.append("flipV")
        
        # Brightness
        if random.random() > 0.5:
            factor = random.uniform(0.7, 1.3)
            enhancer = ImageEnhance.Brightness(augmented)
            augmented = enhancer.enhance(factor)
            transformations.append(f"bright{factor:.2f}")
        
        # Contrast
        if random.random() > 0.5:
            factor = random.uniform(0.8, 1.2)
            enhancer = ImageEnhance.Contrast(augmented)
            augmented = enhancer.enhance(factor)
            transformations.append(f"cont{factor:.2f}")
        
        # Saturation
        if random.random() > 0.5:
            factor = random.uniform(0.8, 1.2)
            enhancer = ImageEnhance.Color(augmented)
            augmented = enhancer.enhance(factor)
            transformations.append(f"sat{factor:.2f}")
        
        # Sharpness
        if random.random() > 0.5:
            factor = random.uniform(0.5, 2.0)
            enhancer = ImageEnhance.Sharpness(augmented)
            augmented = enhancer.enhance(factor)
            transformations.append(f"sharp{factor:.2f}")
        
        # Blur
        if random.random() > 0.7:
            augmented = augmented.filter(ImageFilter.GaussianBlur(radius=random.uniform(0.5, 2.0)))
            transformations.append("blur")
        
        # Crop and resize
        if random.random() > 0.6:
            width, height = augmented.size
            crop_factor = random.uniform(0.9, 1.0)
            new_width = int(width * crop_factor)
            new_height = int(height * crop_factor)
            
            left = random.randint(0, width - new_width)
            top = random.randint(0, height - new_height)
            
            augmented = augmented.crop((left, top, left + new_width, top + new_height))
            augmented = augmented.resize((width, height), Image.LANCZOS)
            transformations.append("crop")
        
        # Save with size limit
        transform_str = "_".join(transformations) if transformations else "none"
        output_path = os.path.join(output_dir, f"{base_name}_aug_{i+1:03d}_{transform_str}.jpg")
        file_size = save_image_with_size_limit(augmented, output_path, max_size_mb)
        
        print(f"  ✓ {os.path.basename(output_path)} ({file_size:.2f} MB)")
    
    print(f"\n✓ Generated {num_variations} variations in {output_dir}/")


def batch_augment(input_dir, output_dir, num_variations=10):
    """Augment all images in a directory."""
    supported_formats = ('.png', '.jpg', '.jpeg', '.bmp', '.gif')
    
    image_files = [f for f in os.listdir(input_dir) 
                   if f.lower().endswith(supported_formats)]
    
    if not image_files:
        print(f"❌ No images found in {input_dir}")
        return
    
    print(f"Found {len(image_files)} image(s) to augment\n")
    
    for img_file in image_files:
        input_path = os.path.join(input_dir, img_file)
        augment_image(input_path, output_dir, num_variations)
        print()


def main():
    parser = argparse.ArgumentParser(
        description='Generate augmented variations of images',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Single image, 10 variations
  python augment_cli.py -i photo.jpg -o output
  
  # Batch process folder, 20 variations each
  python augment_cli.py -i input_folder -o output_folder -n 20
  
  # Single image with custom variation count
  python augment_cli.py -i image.png -o results -n 50
        '''
    )
    
    parser.add_argument('-i', '--input', required=True,
                       help='Input image file or directory')
    parser.add_argument('-o', '--output', required=True,
                       help='Output directory for augmented images')
    parser.add_argument('-n', '--num-variations', type=int, default=10,
                       help='Number of variations to generate (default: 10)')
    parser.add_argument('--seed', type=int, default=None,
                       help='Random seed for reproducibility')
    
    args = parser.parse_args()
    
    # Set random seed if provided
    if args.seed is not None:
        random.seed(args.seed)
        print(f"Using random seed: {args.seed}\n")
    
    # Check if input exists
    if not os.path.exists(args.input):
        print(f"❌ Error: Input path '{args.input}' does not exist")
        sys.exit(1)
    
    print("="*60)
    print("Image Augmentation Tool")
    print("="*60 + "\n")
    
    # Process input
    if os.path.isfile(args.input):
        # Single image
        augment_image(args.input, args.output, args.num_variations)
    elif os.path.isdir(args.input):
        # Directory of images
        batch_augment(args.input, args.output, args.num_variations)
    else:
        print(f"❌ Error: '{args.input}' is not a valid file or directory")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("✓ Done!")
    print("="*60)


if __name__ == "__main__":
    main()
