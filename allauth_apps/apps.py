from allauth.account.apps import AccountConfig


class AllauthAccountConfig(AccountConfig):
    name = 'allauth.account'
    label = 'allauth_account'
    verbose_name = 'Allauth Account'

