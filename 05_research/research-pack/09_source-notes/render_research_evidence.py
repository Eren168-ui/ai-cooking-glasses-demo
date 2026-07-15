from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
FULL = ROOT / "08_screenshots" / "full-page"
CROP = ROOT / "08_screenshots" / "cropped-evidence"

SOURCES = {
    "R004": ("02_industry-reports/R004_中国信通院_AI眼镜关键技术与产业生态_2025.pdf", 19),
    "R007": ("03_egocentric-papers/R007_Damen_EPIC_KITCHENS_2018.pdf", 1),
    "R008": ("03_egocentric-papers/R008_Grauman_Ego4D_2022.pdf", 1),
    "R009": ("03_egocentric-papers/R009_Perrett_HD_EPIC_2025.pdf", 1),
    "R012": ("03_egocentric-papers/R012_Chatterjee_Streaming_VideoLLM_2025.pdf", 1),
    "R014": ("03_egocentric-papers/R014_Verghese_User_in_Loop_2025.pdf", 1),
    "R015": ("04_hci-ar-guidance/R015_Castelo_ARGUS_AR_Task_Guidance_2023.pdf", 1),
    "R017": ("04_hci-ar-guidance/R017_Neumann_Recipe_Enrichment_2021.pdf", 1),
    "R018": ("04_hci-ar-guidance/R018_Samuel_Recipe_Access_Cooking_2024.pdf", 1),
    "R019": ("05_iot-edge-cloud/R019_ETSI_MEC_Use_Cases_2023.pdf", 34),
    "R020": ("05_iot-edge-cloud/R020_Hu_LAECIPS_Edge_Cloud_2024.pdf", 1),
    "R021": ("06_kitchen-user-research/R021_USDA_Eating_Time_Use_2016.pdf", 19),
    "R028": ("02_industry-reports/R028_Omdia_XR_Market_2035_2025.pdf", 5),
    "R029": ("02_industry-reports/R029_中国信通院_RayBan_Meta测试报告_2025.pdf", 9),
}


def render_page(pdf: Path, page: int, output: Path) -> None:
    prefix = output.with_suffix("")
    subprocess.run(
        ["pdftoppm", "-png", "-r", "170", "-f", str(page), "-l", str(page), "-singlefile", str(pdf), str(prefix)],
        check=True,
    )


def main() -> None:
    FULL.mkdir(parents=True, exist_ok=True)
    CROP.mkdir(parents=True, exist_ok=True)
    for rid, (relative, key_page) in SOURCES.items():
        pdf = ROOT / relative
        first = FULL / f"{rid}_full_page.png"
        render_page(pdf, 1, first)
        key = FULL / f"{rid}_key_page.png"
        if key_page == 1:
            key.write_bytes(first.read_bytes())
        else:
            render_page(pdf, key_page, key)

        with Image.open(key) as image:
            width, height = image.size
            if key_page == 1:
                box = (int(width * 0.05), int(height * 0.06), int(width * 0.95), int(height * 0.78))
            else:
                box = (int(width * 0.05), int(height * 0.08), int(width * 0.95), int(height * 0.92))
            image.crop(box).save(CROP / f"{rid}_evidence_crop.png")

    thumbs = []
    for image_path in sorted(CROP.glob("R*_evidence_crop.png")):
        with Image.open(image_path) as image:
            thumb = image.convert("RGB")
            thumb.thumbnail((420, 300))
            canvas = Image.new("RGB", (440, 340), "white")
            canvas.paste(thumb, ((440 - thumb.width) // 2, 28))
            draw = ImageDraw.Draw(canvas)
            draw.text((12, 8), image_path.stem.split("_")[0], fill="black")
            thumbs.append(canvas)

    cols = 3
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 440, rows * 340), (236, 239, 241))
    for index, thumb in enumerate(thumbs):
        sheet.paste(thumb, ((index % cols) * 440, (index // cols) * 340))
    sheet.save(ROOT / "research_contact_sheet.png")


if __name__ == "__main__":
    main()
