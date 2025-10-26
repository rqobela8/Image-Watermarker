from PIL import ImageDraw,ImageFont

def add_text_watermark(image, text="Watermark", position=(50,50), font_size=40):
    """
    image : PIL.Image object
    text : string to add as watermark
    position : tuple (x,y)
    font_size : int
    """
    draw = ImageDraw.Draw(image)

    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    draw.text(position, text, fill=(255,255,255,128), font=font)
    return image