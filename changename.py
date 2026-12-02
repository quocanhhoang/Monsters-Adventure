import os

def rename_files_with_numbers(folder_path, prefix="file_", start_number=1):
    """
    Đổi tên toàn bộ file trong thư mục thành dạng prefix + số thứ tự.
    Ví dụ: file_1.txt, file_2.txt, ...
    
    :param folder_path: Đường dẫn thư mục chứa file
    :param prefix: Tiền tố cho tên file mới
    :param start_number: Số bắt đầu đánh thứ tự
    """
    try:
        if not os.path.isdir(folder_path):
            print(f"Lỗi: '{folder_path}' không phải là thư mục hợp lệ.")
            return

        files = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
        files.sort()  # Sắp xếp để thứ tự ổn định

        if not files:
            print("Không tìm thấy file nào trong thư mục.")
            return

        for index, filename in enumerate(files, start=start_number):
            old_path = os.path.join(folder_path, filename)
            name, ext = os.path.splitext(filename)  # Tách tên và phần mở rộng
            if "{" in prefix:
                try:
                    new_stem = prefix.format(index)
                except (IndexError, KeyError, ValueError):
                    print(f"Lỗi: prefix '{prefix}' phải có dạng 'Bush_{{:02d}}'.")
                    return
            else:
                new_stem = f"{prefix}{index}"

            new_filename = f"{new_stem}{ext}"
            new_path = os.path.join(folder_path, new_filename)

            # Tránh ghi đè nếu tên mới đã tồn tại
            if os.path.abspath(old_path) == os.path.abspath(new_path):
                print(f"Bỏ qua: {filename} đã đúng tên.")
                continue
            if os.path.exists(new_path):
                print(f"Bỏ qua: {new_filename} đã tồn tại.")
                continue

            os.rename(old_path, new_path)
            print(f"Đã đổi: {filename} -> {new_filename}")

        print("Hoàn tất đổi tên file.")

    except Exception as e:
        print(f"Đã xảy ra lỗi: {e}")

# ======== CÁCH SỬ DỤNG ========
if __name__ == "__main__":
    # Thay đường dẫn này bằng thư mục bạn muốn đổi tên file
    folder = r"D:\Adventure\assets\equipments\Weapon"  # Ví dụ: "C:/Users/Admin/Desktop/MyFiles"
    rename_files_with_numbers(folder, prefix="Sword_Level{:02d}", start_number=1)
