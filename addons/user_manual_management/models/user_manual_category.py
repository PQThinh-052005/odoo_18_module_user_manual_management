from odoo import models, fields

class UserManualCategory(models.Model):
    _name = 'user_manual.category'
    
    name = fields.Char(string='Tên Loại', required=True)
    description = fields.Text(string='Mô tả')