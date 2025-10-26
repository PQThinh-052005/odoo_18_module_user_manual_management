from odoo import models, fields, api
from odoo.exceptions import ValidationError

class UserManual(models.Model):
    _name = 'user_manual.manual'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char(string='Tên Tài Liệu', required=True, tracking=True)
    avatar = fields.Image(string='Avatar', max_width=128, max_height=128)
    description = fields.Text(string='Giới thiệu sơ lược')
    version = fields.Char(string='Phiên bản', default='1.0', tracking=True)
    
    allowed_group_ids = fields.Many2many(
        'res.groups',
        string='Dành cho nhóm người dùng',
        help="Để trống nếu tài liệu dành cho tất cả mọi người.",
        default=lambda self: [],
        tracking=True
    )
    
    category_id = fields.Many2one(
        'user_manual.category',
        string='Loại tài liệu',
        required=True,
        tracking=True
    )
    
    attachment_id = fields.Many2one(
        'ir.attachment',
        string='Tệp đính kèm',
        required=True,
        help="Tải lên tệp PDF, Word, Excel, hình ảnh,...",
        domain="['|',('res_model', '=', 'user_manual.manual'),('res_model', '=', False)]",
    )
    
    mimetype = fields.Char(
        related='attachment_id.mimetype',
        string='Loại File',
        readonly=True,
        store=True,# Lưu vào DB để có thể tìm kiếm, lọc
    )
    
    @api.model_create_multi
    def create(self, vals_list):
        """
        Ghi đè hàm create để gán res_model và res_id cho attachment.
        """
        # 1. Gọi hàm create gốc để tạo các record `user_manual` trước.
        #    Lúc này chúng ta mới có ID của chúng.
        records = super(UserManual, self).create(vals_list)
        
        # 2. Lặp qua từng record vừa tạo
        for record in records:
            # 3. Nếu record đó có attachment_id
            if record.attachment_id:
                # 4. Gán quyền sở hữu: Ghi res_model và res_id vào attachment.
                #    Đây chính là bước "kế thừa cơ chế bảo mật" bạn muốn.
                record.attachment_id.write({
                    'res_model': self._name,
                    'res_id': record.id,
                })
        return records

    def write(self, vals):
        """
        Ghi đè hàm write để xử lý khi người dùng thay đổi attachment.
        """
        # 1. Lấy attachment cũ (nếu có) trước khi thực hiện thay đổi
        old_attachments = self.mapped('attachment_id')
        
        # 2. Gọi hàm write gốc để cập nhật record
        res = super(UserManual, self).write(vals)
        
        # 3. Lấy attachment mới sau khi cập nhật
        new_attachments = self.mapped('attachment_id')
        
        # 4. Gán quyền sở hữu cho attachment mới
        if 'attachment_id' in vals:
            for record in self:
                if record.attachment_id:
                    # Kiểm tra xem attachment đã thuộc về record này chưa
                    if record.attachment_id.res_id != record.id:
                        record.attachment_id.write({
                            'res_model': self._name,
                            'res_id': record.id,
                        })
        
        # 5. (Tùy chọn) Xóa liên kết của attachment cũ nếu nó không còn được dùng
        attachments_to_clean = old_attachments - new_attachments
        if attachments_to_clean:
            # Chỉ xóa liên kết, không xóa file
            attachments_to_clean.write({'res_model': False, 'res_id': 0})
            
        return res
    
    
    file_type_display = fields.Char(
        string='Loại File', 
        compute='_compute_file_type_display',
        store=True,
        tracking=True
    )
    
    @api.depends('mimetype')
    def _compute_file_type_display(self):
        """Tính toán tên hiển thị thân thiện cho loại file."""
        for record in self:
            mimetype = record.mimetype or ''
            if 'wordprocessingml' in mimetype:
                record.file_type_display = 'docx'
            elif 'spreadsheetml' in mimetype:
                record.file_type_display = 'xlsx'
            elif 'pdf' in mimetype:
                record.file_type_display = 'pdf'
            elif 'rar' in mimetype:
                record.file_type_display = 'rar'
            elif 'zip' in mimetype:
                record.file_type_display = 'zip'
            else:
                record.file_type_display = 'file'

    def unlink(self):
        """
        Ghi đè hàm unlink để gỡ res_model và res_id ra khỏi attachment khi xóa record user_manual.
        """
        # 1. Lấy tất cả attachment liên quan trước khi xóa
        attachments_to_clean = self.mapped('attachment_id')
        
        # 2. Gỡ res_model và res_id ra khỏi attachment
        if attachments_to_clean:
            attachments_to_clean.write({'res_model': False, 'res_id': 0})
            
        # 3. Gọi hàm unlink gốc để xóa record user_manual
        res = super(UserManual, self).unlink()

        return res