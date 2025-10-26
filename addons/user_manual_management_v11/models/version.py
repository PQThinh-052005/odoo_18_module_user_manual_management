from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Version(models.Model):
    _name = 'version'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char(string='Phiên bản', required=True, tracking=True) 
    
    is_active = fields.Boolean(
        string="Sử dụng",
        default=False,
        tracking=True,
        help="Đánh dấu phiên bản này là phiên bản đang hoạt động (hiện tại) của tài liệu."
    )
    
    user_manual_id = fields.Many2one(
        'user_manual',  
        string='Tài liệu hướng dẫn',
        readonly=True
    )
    
    attachment_id = fields.Many2one(
        'ir.attachment',
        string='Tệp đính kèm',
        required=True,
        help="Tải lên tệp PDF, Word, Excel, hình ảnh,...",
        domain="['|',('res_model', '=', 'user_manual.manual'),('res_model', '=', False)]",
        tracking=True
    )
    
    mimetype = fields.Char(
        related='attachment_id.mimetype',
        string='Loại File',
        readonly=True,
        store=True,# Lưu vào DB 
    )
    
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
    
    @api.model            
    def create(self, vals_list):
        records = super(Version, self).create(vals_list)
        for record in records:
            if record.attachment_id:
                record.attachment_id.write({
                    'res_model': self._name,
                    'res_id': record.id,
                })
        
            if record.is_active:
                active_versions = self.search([
                    ('user_manual_id', '=', record.user_manual_id.id),
                    ('is_active', '=', True),
                    ('id', '!=', record.id) # loại trừ bản ghi hiện tại
                ])
                
                if active_versions: 
                    active_versions.write({'is_active': False})
                
        return records
    
    def unlink(self):
        # 1. Kiểm tra điều kiện cấm xóa
        for record in self:
            if record.is_active:
                
                # Tìm TẤT CẢ các versions của tài liệu cha (bao gồm cả các bản ghi đang bị xóa trong 'self')
                all_versions = self.env['version'].search([
                    ('user_manual_id', '=', record.user_manual_id.id)
                ])

                # Tìm các phiên bản active CÒN LẠI sau khi bản ghi hiện tại bị xóa
                # all_versions - self: Lọc ra các phiên bản nằm trong tập hợp đang bị xóa.
                remaining_versions = all_versions - self

                # Đếm số lượng phiên bản active còn lại 
                remaining_active_count = remaining_versions.filtered('is_active')

                # Nếu bản ghi hiện tại là active và KHÔNG CÒN phiên bản active nào khác sau khi nó bị xóa, thì ngăn xóa.
                if not remaining_active_count:
                    raise ValidationError(
                        "Không thể xóa phiên bản đang hoạt động này vì mỗi tài liệu phải luôn có ít nhất "
                        "một phiên bản được đánh dấu là 'Sử dụng' (Active). Vui lòng kích hoạt phiên bản khác trước khi xóa."
                    )
        
        # 2. Ngắt liên kết và Re-link Attachment để ngăn Odoo tự động xóa
        
        # Lấy tất cả các tệp đính kèm duy nhất từ tập hợp đang bị xóa
        attachments_to_relink = self.filtered('attachment_id').mapped('attachment_id')
        
        # Lặp qua tập hợp attachments duy nhất và re-link chúng về user_manual cha
        for attachment in attachments_to_relink:
            # Lấy user_manual_id của một trong các version đang trỏ đến attachment này
            manual_id = self.filtered(lambda r: r.attachment_id.id == attachment.id)[:1].user_manual_id.id
            
            # Re-link attachment về User Manual cha TRƯỚC khi version bị xóa
            attachment.write({
                'res_model': 'version',
                'res_id': manual_id,
            })
            
        # 3. Tiến hành xóa bản ghi 'version'
        result = super(Version, self).unlink()
        
        return result
    
    
    def write(self, vals):
        manuals_to_update = self.mapped('user_manual_id')
        
        if 'is_active' in vals and vals['is_active']:
            for record in self: 
                active_versions = self.search([
                    ('user_manual_id', '=', record.user_manual_id.id),
                    ('is_active', '=', True),
                    ('id', '!=', record.id) # loại trừ bản ghi hiện tại
                ])
                
                if active_versions: 
                    active_versions.write({'is_active': False})
        result = super(Version, self).write(vals)
        
        if 'is_active' in vals and manuals_to_update:
            manuals_to_update._compute_active_version()
        
        return result
