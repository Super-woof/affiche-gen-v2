from PIL import Image, ImageDraw, ImageFont, ImageFilter
from resource_path import resource_path
import os
import constants

FONT_SIZE = 124
FONT_COLOR = (255, 255, 255)  # white
BORDER_COLOR = (0, 0, 0)  # black
SHADOW_OFFSET = 7
TEMP_FILE = []

def clean_temp():
    for file in TEMP_FILE:
        try:
            os.remove(file)
        except:
            pass

def loadBaseImage(file:str) -> Image.Image:
    image = Image.open(file)
    
    image.save(resource_path(f"assets/{os.path.basename(file)}_temp.png"), dpi=(72,72))
    TEMP_FILE.append(f"assets/{os.path.basename(file)}_temp.png")
    return Image.open(resource_path(f"assets/{os.path.basename(file)}_temp.png"))

def renderImage(file:str) -> Image.Image:
    image = loadBaseImage(file)

    if image.width < image.height:
        return image

    if round(image.width / image.height, 3) != round(16 / 9, 3):
        img_front = image.resize((1440, 1080))
        image_back = img_front.crop((0, 135, 1440, 945))
        
        image = image_back.filter(ImageFilter.GaussianBlur(20))
        image.paste(img_front.resize((1080, 810)), (180, 0))

    # image = image.resize((1280, 720)) 
    return image

def loadFont(font_path) -> ImageFont:
    # return ImageFont.truetype(resource_path("./assets/arial-unicode-ms-bold.ttf"), FONT_SIZE)
    return ImageFont.truetype(resource_path(font_path), FONT_SIZE)

def addShadow(text: str, font_path: str, pad:int=15) -> Image:
    font = loadFont(font_path)
    shadow_color = (0, 0, 0, 100)

    if '/' in text:
        top, bot = text.split('/')
        top = top.strip()
        bot = bot.strip()
    else:
        top = text
        bot = ""

    w, h = get_text_dimensions(top if len(top) > len(bot) else bot, font)
    shadow_image = Image.new("RGBA", (w + 20, int(h * 2) + 25), (0, 0, 0, 0))

    shadow_draw = ImageDraw.Draw(shadow_image)

    if top:
        x, y, h = calculateTextPosition(shadow_image, top, font, bot)
        shadow_position_top = (x + SHADOW_OFFSET, y + SHADOW_OFFSET)
        shadow_draw.text(shadow_position_top, top, font=font, fill=shadow_color)
    
    if bot:
        x, y, h = calculateTextPosition(shadow_image, bot, font, bot)
        shadow_position_bot = (x + SHADOW_OFFSET, y + h + SHADOW_OFFSET + pad)
        shadow_draw.text(shadow_position_bot, bot, font=font, fill=shadow_color)

    return Image.alpha_composite(shadow_image.convert("RGBA"), shadow_image)

def drawText(image: Image, text: str, font_path: str, border: int, padding) -> Image:
    font = loadFont(font_path)
    draw = ImageDraw.Draw(image)
    
    if '/' in text:
        top, bot = text.split('/')
        top = top.strip()
        bot = bot.strip()
    else:
        top = text
        bot = ""

    if top:
        x, y, h = calculateTextPosition(image, top, font, bot)
        draw.text((x, y), top, font=font, fill=FONT_COLOR, spacing=21, stroke_width=border, stroke_fill=BORDER_COLOR)

    # padding = 5
    if bot:
        print(padding)
        x, y, h = calculateTextPosition(image, bot, font, bot)
        draw.text((x, y + h + padding), bot, font=font, fill=FONT_COLOR, spacing=21, stroke_width=border, stroke_fill=BORDER_COLOR)

    return image

def get_text_dimensions(text_string: str, font: ImageFont) -> tuple:
    # https://stackoverflow.com/a/46220683/9263761
    # ascent, descent = font.getmetrics()
    _,_ ,text_width, text_height = font.getbbox(text_string)

    # text_width = font.getmask(text_string).getbbox()[2]
    # text_height = font.getmask(text_string).getbbox()[3] + descent

    return (text_width, text_height)

def calculateTextPosition(image: Image, text: str, font: ImageFont, isBot: str) -> tuple:
    # _, _, text_width, text_height = ImageFont.ImageFont.getbbox(font, text)
    text_width, text_height = get_text_dimensions(text, font)
    
    x = (image.width // 2 - (text_width) // 2) 
    y = (image.height - text_height) // 2

    if isBot:
        y = (image.height - 2 * text_height) // 2 - 15
        # y = (image.height - text_height) // 2 + (text_height + 15) // 2

    return x, y, text_height

# buildParams = {
#             "posterPath": self.imagesFiles[0],
#             "logoPath": self.logo_path,
#             "logo_pos": self.xyLogo,
#             "logo_scale": self.logoScale,
#             "text": self.txt_input.get().strip(),
#             "text_pos": self.xyText,
#             "text_scale": self.textScale,
#             "logoFK_pos": self.xLogoFK,
#             "border": int(self.border_slider.get()),
#             "side": self.side.get()
#         }

def resizeLogo(logo: Image, posterHeight: int, scaleFactor: float) -> Image:
    h = int(posterHeight * constants.LOGO_FACTOR * scaleFactor)
    w = int(logo.size[0] * (h / logo.size[1]))
    return logo.resize((w, h))

def resizeText(textImage: Image, ratio: float, scaleFactor: float) -> str:
   return textImage.resize((int(textImage.size[0] * constants.TEXT_FACTOR * scaleFactor * ratio), int(textImage.size[1] * constants.TEXT_FACTOR * scaleFactor * ratio)))

def resizeFK(logoFK: Image, posterSize: tuple[int, int]) -> Image:
    w = int(posterSize[0] * (0.17 if posterSize[0] < posterSize[1] else (90/1280)))
    h = int(logoFK.size[1] * w / logoFK.size[0])
    return logoFK.resize((w, h))

def build_final(buildParams) -> Image:
    poster = renderImage(buildParams["posterPath"])
    ratio = poster.size[1] / buildParams["currentHeight"]
    
    logo = loadBaseImage(buildParams["logoPath"])
    logo = resizeLogo(logo, poster.size[1], buildParams["logo_scale"]).convert("RGBA")

    x, y = int(buildParams["logo_pos"][0] * ratio - logo.size[0] / 2), int(buildParams["logo_pos"][1] * ratio - logo.size[1] / 2)
    poster.paste(logo, (x, y), mask=logo)

    if buildParams["text"]:
        if poster.size[0] > poster.size[1]:
            buildParams["text"] = buildParams["text"].upper()

        bottom_margin, pad = (0.70, 15) if '/' in buildParams["text"] and poster.width > poster.height else (0.5,5)

        txtImage = addShadow(buildParams["text"], buildParams["fontPath"], pad)
        txtImage = drawText(txtImage, buildParams["text"], buildParams["fontPath"], buildParams["border"], pad)
        txtImage = resizeText(txtImage, ratio, buildParams["text_scale"])
        
        # bottom_margin = 0.5
        x, y = int(buildParams["text_pos"][0] * ratio - txtImage.size[0] / 2), int(buildParams["text_pos"][1] * ratio - txtImage.size[1] * bottom_margin)
        poster.paste(txtImage, (x, y), mask=txtImage)
    
    print(buildParams["logoFK_pos"])
    if poster.size[0] > poster.size[1]:
        logoFK = resizeFK(Image.open(resource_path("assets/logo.png")), poster.size)
        x, y = int(buildParams["logoFK_pos"] * ratio - logoFK.size[0] / 2), 0
    else:
        logoFK = resizeFK(Image.open(resource_path("assets/logoFK.png")), poster.size)
        x, y = int(buildParams["logoFK_pos"] * ratio - logoFK.size[0] / 2), 0 if buildParams["side"] == "Haut" else int(poster.size[1] - logoFK.size[1])
    
    poster.paste(logoFK, (x, y), mask=logoFK)

    return poster