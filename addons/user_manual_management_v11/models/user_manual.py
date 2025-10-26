from odoo import models, fields, api
from odoo.exceptions import ValidationError

class UserManual(models.Model):
    _name = 'user_manual'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char(string='Tên tài liệu', required=True, tracking=True)
    
    avatar = fields.Image(string='Avatar')
    
    description = fields.Text(string='Giới thiệu sơ lược')
    
    category_id = fields.Many2one(
        'category',
        string='Loại tài liệu',
        required=True,
        tracking=True
    )
    
    version_ids = fields.One2many(
        'version',
        'user_manual_id',
        string='Các phiên bản tài liệu'
    )
    
    active_version_id = fields.Many2one(
        'version',
        string='Phiên bản hiện tại',
        compute='_compute_active_version',
        store=True,
    )
    
    active_version_name = fields.Char(
        string='Tên phiên bản hiện tại',
        related='active_version_id.name',
        store=True,
        readonly=True,
        tracking=True
    )
    
    allowed_group_ids = fields.Many2many(
        'res.groups',
        string='Dành cho nhóm người dùng',
        help="Để trống nếu tài liệu dành cho tất cả mọi người.",
        default=lambda self: [],
        tracking=True
    )
    
    active_attachment_id = fields.Many2one(
        'ir.attachment',
        string='Tệp Đính Kèm Hiện Tại',
        related='active_version_id.attachment_id',
        store=False, # Không cần lưu vào DB vì nó là related
        readonly=True
    )
    
    active_attachment_name = fields.Char(
        string='Tên Tệp Hiện Tại',
        related='active_version_id.attachment_id.name',
        store=False, 
        readonly=True
    )
    
    file_type = fields.Char(
        string='Loại Tệp',
        related='active_version_id.file_type_display',
        store=False,
        readonly=True
    )
    
    active_attachment_datas = fields.Binary(
        string='Dữ liệu Tệp (Proxy)',
        related='active_version_id.attachment_id.datas', # Liên kết trực tiếp đến trường datas
        readonly=True,
        store=False, 
    )
    
    @api.depends('version_ids.is_active')
    def _compute_active_version(self):
        for manual in self:
            active_version = manual.version_ids.filtered(lambda v: v.is_active)
            if active_version:
                manual.active_version_id = active_version[0]
            else:
                manual.active_version_id = False
                
    @api.constrains('version_ids')
    def _check_at_least_one_active_version(self):
        for manual in self:
            # Chỉ kiểm tra nếu manual này đã có ít nhất một phiên bản
            if manual.version_ids:
                active_count = manual.version_ids.filtered(lambda v: v.is_active)
                # Kiểm tra nếu số lượng phiên bản active là 0
                if not active_count:
                    raise ValidationError(
                        'Mỗi tài liệu hướng dẫn phải có ít nhất một phiên bản được đánh dấu là "Sử dụng" (Active).'
                    )