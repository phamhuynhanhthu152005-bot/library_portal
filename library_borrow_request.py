from odoo import models, fields

class LibraryBorrowRequest(models.Model):
    _name = 'library.borrow.request'
    _description = 'Yêu cầu mượn sách từ độc giả'

    name = fields.Char(string='Tên người mượn')
    email = fields.Char(string='Email', required=True)
    phone = fields.Char(string='Số điện thoại')
    book_id = fields.Many2one('library.book', string='Sách mượn', required=True)
    request_date = fields.Datetime(string='Ngày yêu cầu', default=fields.Datetime.now)
    state = fields.Selection([
        ('draft', 'Dự thảo'),
        ('confirmed', 'Đã duyệt'),
        ('rejected', 'Từ chối')
    ], string='Trạng thái', default='draft')