{
    'name': 'Payment:ESewa V2',
    'version': "18.0.1.0.0",
    'category': 'Services',
    'sequence': -100,
    'author': 'Devendra Stha',
    'summary': 'Esewa Payment Gateway Integration for Odoo 18',
    'description': 'Esewa Payment Gateway Integration for Odoo 18',
    'depends': ['payment','website_sale'],
     'data': [
        'views/views.xml',
        'data/data.xml'
    ],
    'application': True,
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
}
