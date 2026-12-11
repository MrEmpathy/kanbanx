from rest_framework.permissions import DjangoModelPermissions


class PermisosModeloConLectura(DjangoModelPermissions):
    """
    Permisos de la API REST basados en los permisos de modelo de Django.

    DjangoModelPermissions exige usuario autenticado y revisa add_, change_
    y delete_ según el método HTTP, pero deja leer (GET) a cualquier usuario
    autenticado. Aquí también se exige view_<modelo> para GET, HEAD y
    OPTIONS, de modo que la API respeta los mismos grupos y permisos que el
    CRUD web.
    """

    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }
