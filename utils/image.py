from PIL import Image
from io import BytesIO
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..index import CustomClient


async def gen_ship(bot: "CustomClient", user: str, user2: str) -> BytesIO:
    """ Generate a ship image. """
    base = Image.new("RGBA", (3 * 128, 128))

    try:
        fetch_av = await bot.state.http.request("GET", user, res_method="read")
        av = Image.open(BytesIO(fetch_av.response)).convert("RGBA")
    except Exception:
        av = Image.open("./assets/default.png").convert("RGBA")

    try:
        fetch_av2 = await bot.state.http.request("GET", user2, res_method="read")
        av2 = Image.open(BytesIO(fetch_av2.response)).convert("RGBA")
    except Exception:
        av2 = Image.open("./assets/default.png").convert("RGBA")

    av = av.resize((128, 128))
    av2 = av2.resize((128, 128))
    mid = Image.open("assets/images/heart.png")

    base.paste(av, (0, 0))
    base.paste(mid, (128, 0))
    base.paste(av2, (256, 0))

    b = BytesIO()
    base.save(b, "PNG")
    b.seek(0)
    return b


async def create_shame(bot: "CustomClient", url: str):
    """ Create a shame image. """
    base = Image.open("assets/generators/shame/under.png")
    overlay = Image.open("assets/generators/shame/over.png")

    fetch_url = await bot.state.http.request("GET", url, res_method="read")

    image = Image.open(BytesIO(fetch_url.response)).convert("RGBA")
    face = image.resize((240, 240))

    base.paste(face, (680, 530), face)
    base.paste(overlay, (0, 0), overlay)

    bio = BytesIO()
    base.save(bio, "PNG")
    bio.seek(0)
    return bio
