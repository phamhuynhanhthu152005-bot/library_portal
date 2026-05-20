{
    'name': 'Library Portal',
    'version': '1.0',
    'category': 'Website',
    'summary': 'Quản lý sách và đăng ký mượn sách qua Website Portal',
    'author': 'Nhóm của Thu',
    'depends': ['base', 'website'],
    'data': [
        'security/ir.model.access.csv',
        'views/library_templates.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}