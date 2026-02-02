from PIL import Image, ImageDraw

def create_icon(size, filename):
    # Create a simple cookie icon
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Background circle (cookie color)
    padding = size // 8
    draw.ellipse([padding, padding, size - padding, size - padding], fill='#D4A574')
    
    # Chocolate chips
    chip_size = max(2, size // 10)
    chip_positions = [
        (0.3, 0.35), (0.55, 0.25), (0.7, 0.5),
        (0.35, 0.6), (0.55, 0.7), (0.45, 0.45)
    ]
    for px, py in chip_positions:
        x = int(size * px)
        y = int(size * py)
        draw.ellipse([x - chip_size, y - chip_size, x + chip_size, y + chip_size], fill='#5D4037')
    
    img.save(filename)

create_icon(16, 'icon16.png')
create_icon(48, 'icon48.png')
create_icon(128, 'icon128.png')
print('Icons created!')
