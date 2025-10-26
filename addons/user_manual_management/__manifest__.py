{
    'name': 'User Manual Management',
    'summary': 'Quản lý tài liệu hướng dẫn sử dụng',
    'author': 'Quang Thinh',
    'sequence': 10,
    'version': '1.0',
    'depends': ['base', 'mail'],
    'data': [
        'security/user_manual_management_security.xml',
        'security/ir.model.access.csv',
        'views/user_manual_views.xml',
        'views/user_manual_category.xml',
        'views/user_manual_menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'user_manual_management/static/src/js/custom_user_item.js',
            'user_manual_management/static/src/js/description_counter.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}