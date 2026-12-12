from slowapi import Limiter
from slowapi.util import get_remote_address

# Cuenta los pedidos por dirección IP de quien los hace.
limiter = Limiter(key_func=get_remote_address)

# Máximo de pedidos por IP en las rutas de login y registro.
LIMITE_AUTH = "5/minute"