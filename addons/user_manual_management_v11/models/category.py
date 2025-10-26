from odoo import models, fields, api

class Category(models.Model):
    _name = 'category'
    
    name = fields.Char(string='Tên Loại Tài liệu', required=True)
    
    user_manual_ids = fields.One2many(
        'user_manual',
        'category_id',
        string='Các tài liệu'
    )
    
    user_manual_count = fields.Integer(
        string='Số lượng Tài liệu',
        compute='_compute_user_manual_count',
        store=True
    )
    
    @api.depends('user_manual_ids')
    def _compute_user_manual_count(self):
        for category in self:
            category.user_manual_count = len(category.user_manual_ids)
