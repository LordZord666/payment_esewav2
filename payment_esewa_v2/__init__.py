from . import controllers
from . import models


from odoo.addons.payment import setup_provider, reset_payment_provider


def post_init_hook(env):
    setup_provider(env, 'esewa-v2')


def uninstall_hook(env):
    reset_payment_provider(env, 'esewa-v2')