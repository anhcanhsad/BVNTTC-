# TOÀN CẢNH THÔNG TIN – Bản tin theo dõi và kiểm chứng

Một website tĩnh phong cách báo điện tử, dùng cho giảng dạy và nghiên cứu về thông tin, quan điểm trên không gian mạng Việt Nam.

## Cấu trúc

- `index.html`: trang báo chính (GitHub Pages sẽ tự mở tệp này).
- `code.html`: bản HTML độc lập để xem mã nguồn hoặc dùng làm bản sao.
- `data/feed.json`: dữ liệu đầu mối tin tức lấy tự động từ RSS.
- `data/editorial.json`: bài viết/hồ sơ do ban biên tập tự thẩm định và đăng.
- `scripts/update_news.py`: đọc RSS, lọc từ khóa, khử trùng lặp và ghi `feed.json`.
- `.github/workflows/update-news.yml`: tự chạy hằng ngày lúc 07:30 giờ Việt Nam; có thể chạy thủ công từ tab Actions.

## Cách đưa lên GitHub Pages

1. Tạo repository mới trên GitHub.
2. Tải toàn bộ nội dung thư mục này lên thư mục gốc repository, giữ nguyên cấu trúc thư mục.
3. Vào **Settings → Pages**; chọn **Deploy from a branch**, branch `main`, folder `/(root)`, rồi Save.
4. Vào **Actions** và bật workflow nếu GitHub yêu cầu.
5. Chọn workflow **Update daily news leads** → **Run workflow** để chạy lần đầu. Sau đó workflow tự chạy theo lịch mỗi ngày (GitHub có thể trễ so với giờ đặt lịch).
6. Sau khi Pages triển khai, chia sẻ địa chỉ `https://TEN-TAI-KHOAN.github.io/TEN-REPOSITORY/`.

## Cơ chế cập nhật

Hệ thống lấy RSS từ một số nguồn báo điện tử và Google News RSS truy vấn các cụm từ như “thông tin sai sự thật”, “tin giả”, “xuyên tạc”, “giả mạo”, “bịa đặt”. Script chỉ làm nhiệm vụ tìm **đầu mối bài viết**. Các bài được hiển thị với nhãn **Nguồn báo chí liên quan**, không tự động gắn nhãn sai trái/thù địch, không tự kết luận đúng/sai.

Facebook và các mạng xã hội không được tự động thu thập trong bản này. Bài đăng công khai trên mạng xã hội cần biên tập viên ghi nhận đường dẫn, ngày giờ, bối cảnh, ảnh chụp/đường lưu phù hợp và đối chiếu trước khi đưa vào `editorial.json`. Không dùng scraping vượt điều khoản nền tảng, không lưu dữ liệu cá nhân không cần thiết và không đăng lại nội dung nhạy cảm.

## Đăng bài đã thẩm định

Mở `data/editorial.json` và thêm đối tượng vào mảng `articles`:

```json
{
  "id": "2026-12-17-001",
  "title": "Tiêu đề mô tả chính xác nội dung được kiểm chứng",
  "date": "2026-12-17T08:30:00+07:00",
  "topic": "Mạng xã hội",
  "platform": "Facebook",
  "status": "checking",
  "source": "Tên trang/báo hoặc tài khoản công khai",
  "url": "https://example.org/bai-viet-goc",
  "summary": "Tóm tắt trung tính, nêu rõ đây là tuyên bố nào và điều gì đang được đối chiếu.",
  "claim": "Mệnh đề cụ thể cần kiểm chứng.",
  "analysis": "Nguồn đối chiếu, dữ liệu đã có, thông tin còn thiếu và giới hạn kết luận.",
  "editor": "Ban biên tập"
}
```

Giá trị `status` hỗ trợ:
- `verified`: đã xác minh có đủ căn cứ cho kết luận ghi trong bài;
- `checking`: đang kiểm chứng;
- `unverified`: chưa đủ căn cứ kết luận;
- `corrected`: đã có đính chính/cập nhật.

Một bài biên tập nên có liên kết tới nội dung gốc (nếu công khai), nguồn xác minh chính thức hoặc tài liệu gốc, thời gian đăng và thời gian sự kiện (nếu khác nhau). Đăng bài mới bằng cách commit thay đổi `editorial.json`; GitHub Pages tự cập nhật sau khi deploy.

## Lưu ý quan trọng

- RSS và từ khóa có thể bỏ sót tin, tạo kết quả không liên quan hoặc truy cập thất bại. Không coi đây là hệ thống giám sát toàn bộ Internet.
- Nội dung trên báo chí về một vụ việc không tự động chứng minh mọi chi tiết đã đúng; cần đọc bài gốc và kiểm tra tài liệu đính kèm.
- Phê bình, phản biện chính sách và bất đồng quan điểm không mặc nhiên là thông tin sai sự thật hoặc nội dung vi phạm.
- Chỉ công bố tài liệu được phép công khai; không đăng bí mật nhà nước, thông tin cá nhân hoặc dữ liệu nghiệp vụ.
- Tôn trọng điều khoản sử dụng RSS của từng đơn vị; website chỉ hiển thị tiêu đề, trích yếu ngắn và liên kết đến nguồn, không sao chép toàn văn.
