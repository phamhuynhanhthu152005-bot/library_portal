from odoo import http
from odoo.http import request

class LibraryPortal(http.Controller):

    # --- YÊU CẦU 2.1: TRANG DANH SÁCH SÁCH ---
    @http.route('/library/books', type='http', auth='public', website=True)
    def library_books(self, **kwargs):
        # Lấy tất cả sách có trạng thái là còn sách (available)
        books = request.env['library.book'].sudo().search([('state', '=', 'available')])
        # Render dữ liệu ra template QWeb HTML
        return request.render('library_portal.books_list_template', {
            'books': books
        })

    # --- YÊU CẦU 2.2: TRANG CHI TIẾT SÁCH ---
    @http.route('/library/book/<int:id>', type='http', auth='public', website=True)
    def library_book_detail(self, id, **kwargs):
        # Tìm cuốn sách theo ID được truyền động trên thanh URL
        book = request.env['library.book'].sudo().browse(id)
        # Kiểm tra xem sách có tồn tại và đang sẵn sàng không
        if not book.exists() or book.state != 'available':
            return request.not_found()  # Trả về trang lỗi 404 chuẩn của Odoo
        
        return request.render('library_portal.book_detail_template', {
            'book': book
        })

    # --- YÊU CẦU 2.3: FORM ĐĂNG KÝ MƯỢN SÁCH (GET & POST) ---
    # Hàm hiển thị Form (GET)
    @http.route('/library/borrow/<int:book_id>', type='http', auth='public', website=True)
    def library_borrow_form(self, book_id, **kwargs):
        book = request.env['library.book'].sudo().browse(book_id)
        if not book.exists():
            return request.not_found()
        return request.render('library_portal.borrow_form_template', {
            'book': book,
            'values': {}  # Truyền dictionary rỗng cho lần đầu tiên tải trang
        })

    # Hàm xử lý nút Submit Form gửi lên (POST)
    @http.route('/library/borrow/submit', type='http', methods=['POST'], auth='public', website=True, csrf=True)
    def library_borrow_submit(self, **post):
        # Lấy dữ liệu từ thẻ input của form
        book_id = int(post.get('book_id', 0))
        name = post.get('name', '').strip()
        email = post.get('email', '').strip()
        phone = post.get('phone', '').strip()

        book = request.env['library.book'].sudo().browse(book_id)
        errors = []

        # Validate dữ liệu theo yêu cầu
        if not name:
            errors.append("Tên người mượn không được để trống!")
        if not email or '@' not in email:
            errors.append("Email không hợp lệ (phải chứa ký tự '@')!")

        # Nếu có lỗi, render lại form cũ và hiển thị thông báo lỗi kèm giữ lại data cũ
        if errors:
            return request.render('library_portal.borrow_form_template', {
                'book': book,
                'errors': errors,
                'values': post  # Giữ nguyên giá trị cũ để người dùng không phải nhập lại
            })

        # Nếu hợp lệ: Tạo bản ghi yêu cầu mượn mới vào hệ thống
        borrow_request = request.env['library.borrow.request'].sudo().create({
            'name': name,
            'email': email,
            'phone': phone,
            'book_id': book_id,
        })

        # Điều hướng (Redirect) sang trang cảm ơn
        return request.redirect(f'/library/borrow/thank-you?request_id={borrow_request.id}')

    # Trang hiển thị cảm ơn sau khi đăng ký thành công
    @http.route('/library/borrow/thank-you', type='http', auth='public', website=True)
    def library_borrow_thank_you(self, **kwargs):
        request_id = kwargs.get('request_id')
        return request.render('library_portal.thank_you_template', {
            'request_id': request_id
        })

    # --- YÊU CẦU 3.1: API LẤY DANH SÁCH SÁCH ---
    @http.route('/api/library/books', type='json', auth='public')
    def api_library_books(self, **kwargs):
        books = request.env['library.book'].sudo().search([('state', '=', 'available')])
        result = []
        for book in books:
            result.append({
                'id': book.id,
                'name': book.name,
                'author': book.author,
                'quantity': book.quantity
            })
        return result  # Odoo tự động chuyển list/dict sang định dạng JSON trả về

    # --- YÊU CẦU 3.2: API TẠO BORROW REQUEST ---
    @http.route('/api/library/borrow', type='json', auth='public', methods=['POST'])
    def api_library_borrow(self, **kwargs):
        # Lấy dữ liệu truyền vào từ JSON Body Request
        name = kwargs.get('name')
        email = kwargs.get('email')
        phone = kwargs.get('phone')
        book_id = kwargs.get('book_id')

        # Tự động kiểm tra tính hợp lệ
        book = request.env['library.book'].sudo().browse(book_id)
        if not book.exists() or book.quantity <= 0:
            return {"success": False, "error": "Sách không tồn tại hoặc đã hết số lượng tồn kho!"}

        if not name or not email or '@' not in email:
            return {"success": False, "error": "Dữ liệu họ tên hoặc email không hợp lệ!"}

        # Tạo bản ghi mới qua API
        borrow_request = request.env['library.borrow.request'].sudo().create({
            'name': name,
            'email': email,
            'phone': phone,
            'book_id': book_id,
        })
        return {"success": True, "request_id": borrow_request.id}

    # --- YÊU CẦU 3.3: API YÊU CẦU ĐĂNG NHẬP ---
    @http.route('/api/library/my-requests', type='json', auth='user')
    def api_my_requests(self, **kwargs):
        # Vì auth='user' nên chỉ người dùng đăng nhập thành công mới vào được đây
        current_user = request.env.user
        user_email = current_user.partner_id.email

        if not user_email:
            return {"success": False, "error": "Tài khoản của bạn chưa cấu hình địa chỉ Email hệ thống!"}

        # Tìm các phiếu mượn trùng khớp với Email người đăng nhập
        my_requests = request.env['library.borrow.request'].sudo().search([('email', '=', user_email)])
        
        result = []
        for req in my_requests:
            result.append({
                'request_id': req.id,
                'name': req.name,
                'book': req.book_id.name,
                'request_date': req.request_date,
                'state': req.state
            })
        return result