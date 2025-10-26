{
    'name': 'User Manual Management V1.1',
    'summary': 'Quản lý tài liệu hướng dẫn sử dụng',
    'author': 'Quang Thinh',
    'sequence': 11,
    'version': '1.1',
    'depends': ['base', 'mail'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/user_views.xml',
        'views/manager_views.xml',
        'views/menu_views.xml'
    ],
    'assets': {
        'web.assets_backend': [
            'user_manual_management_v11/static/src/js/custom_dropdown_item.js'
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}