import os
from PIL import Image

def crop_frame(frame):
    frame = frame.convert("RGBA")
    datas = frame.getdata()

    non_empty_pixels = [
        (x, y)
        for y in range(frame.height)
        for x in range(frame.width)
        if datas[y * frame.width + x][3] != 0  # alpha khác 0
    ]

    if not non_empty_pixels:
        return frame

    min_x = min(p[0] for p in non_empty_pixels)
    max_x = max(p[0] for p in non_empty_pixels)
    min_y = min(p[1] for p in non_empty_pixels)
    max_y = max(p[1] for p in non_empty_pixels)

    return frame.crop((min_x, min_y, max_x + 1, max_y + 1))


def split_and_crop_sprite_sheet(sheet_path, frame_w, frame_h, output_dir, prefix="frame"):
    img = Image.open(sheet_path)
    sheet_w, sheet_h = img.size

    cols = sheet_w // frame_w
    rows = sheet_h // frame_h

    frame_index = 0
    for row in range(rows):
        for col in range(cols):
            x0 = col * frame_w
            y0 = row * frame_h
            x1 = x0 + frame_w
            y1 = y0 + frame_h
            frame = img.crop((x0, y0, x1, y1))

            cropped = crop_frame(frame)

            filename = f"{prefix}_{frame_index}.png"
            cropped.save(os.path.join(output_dir, filename))
            frame_index += 1


def process_all_images(input_dir, frame_w, frame_h):
    output_dir = os.path.join(input_dir, "output_frames")
    os.makedirs(output_dir, exist_ok=True)

    for file in os.listdir(input_dir):
        if file.lower().endswith((".png", ".jpg", ".jpeg")):
            sheet_path = os.path.join(input_dir, file)
            prefix = os.path.splitext(file)[0]  # tên file làm prefix
            split_and_crop_sprite_sheet(sheet_path, frame_w, frame_h, output_dir, prefix)


# Ví dụ sử dụng
process_all_images(
    r"C:\Users\quoca\Downloads\ezgif-split",  # thư mục chứa sprite sheets
    64, 64  # tile size (w,h)
)