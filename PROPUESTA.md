📄 Documento de Especificación de Requerimientos de Sistema (SRS)

Proyecto: API REST - Plataforma E-Commerce Multi-Rol (Marketplace)
Versión: 1.0
Arquitectura: Modular (Rutas, Servicios, Esquemas, Modelos, CRUD)
1. Stack Tecnológico y Dependencias

Para asegurar un entorno de producción seguro y moderno, el entorno virtual (.venv) debe contar estrictamente con las siguientes librerías:

    Core Web: fastapi, uvicorn (Servidor ASGI asíncrono).

    Validación de Datos: pydantic[email] (Para validación estricta, incluyendo emails con email-validator).

    Base de Datos y ORM: sqlalchemy, psycopg2-binary (Si decides dar el salto a PostgreSQL) o mantener sqlite nativo para desarrollo.

    Migraciones: alembic (Obligatorio para no perder datos al modificar tablas).

    Seguridad y Autenticación: passlib[bcrypt] (Hashing de contraseñas), python-jose[cryptography] (Firma y verificación de tokens JWT), python-multipart (Para procesar formularios de inicio de sesión OAuth2).

2. Roles y Control de Acceso (Seguridad JWT)

El sistema manejará un flujo de autenticación mediante tokens JWT. Se distinguen dos perfiles de usuario que gobernarán los permisos de las rutas:

    Cliente: Puede navegar el catálogo público, realizar compras (crear pedidos) y consultar exclusivamente su propio historial de pedidos.

    Vendedor: Puede gestionar su inventario (crear, actualizar, desactivar sus propios productos) y visualizar únicamente los pedidos que contengan artículos de su propiedad.

3. Entidades de Base de Datos (Modelos SQLAlchemy)

La base de datos debe ser relacional y garantizar la integridad referencial. Necesitarás al menos estas 4 tablas principales:
A. Tabla Usuarios

    id: Entero, Llave Primaria (PK).

    email: String, Único, Indexado (Requerido para login).

    hashed_password: String (Texto cifrado por bcrypt).

    rol: String (Debe aceptar solo "cliente" o "vendedor").

    activo: Booleano (Por defecto True).

B. Tabla Productos

    id: Entero, PK.

    vendedor_id: Entero, Llave Foránea (FK) apuntando a Usuarios.id.

    nombre: String.

    descripcion: String.

    precio: Decimal / Float (Debe ser > 0).

    stock: Entero (Debe ser >= 0).

    activo: Booleano (Si es False, no se muestra en el catálogo público).

C. Tabla Pedidos

    id: Entero, PK.

    cliente_id: Entero, FK apuntando a Usuarios.id.

    total: Decimal / Float (Suma del costo de los productos).

    estado: String (Ej: "pendiente", "pagado", "enviado").

    fecha_creacion: DateTime (Generado automáticamente).

D. Tabla Detalle_Pedidos (Tabla Intermedia Crucial)

    id: Entero, PK.

    pedido_id: Entero, FK apuntando a Pedidos.id.

    producto_id: Entero, FK apuntando a Productos.id.

    cantidad: Entero.

    precio_unitario_congelado: Decimal / Float. (Nota de negocio: El precio del producto debe copiarse aquí al momento de la compra para que, si el vendedor sube el precio mañana, el historial del pedido no se altere).

4. Rutas y Endpoints a Desarrollar (API REST)
Autenticación y Cuentas (/auth y /usuarios)

    POST /auth/registro -> Crea un nuevo usuario validando que el email no exista previamente.

    POST /auth/login -> Recibe credenciales, valida el hash y retorna el token JWT.

Catálogo y Gestión de Productos (/productos)

    GET /productos -> (Público) Lista todos los productos donde activo == True y stock > 0.

    POST /productos -> (Protegido: Vendedor) Crea un nuevo producto asignando automáticamente el vendedor_id extraído del token JWT.

    PUT /productos/{id} -> (Protegido: Vendedor) Modifica un producto. Regla: Un vendedor no puede editar un producto que pertenezca a otro vendedor.

Proceso de Compra (/pedidos)

    POST /pedidos -> (Protegido: Cliente) Recibe una lista de IDs de productos y cantidades.

    GET /pedidos/mis-pedidos -> (Protegido: Cliente) Devuelve los pedidos hechos por el usuario autenticado.

5. Reglas de Negocio Estrictas y Excepciones

    Validación de Stock en Tiempo Real: Al momento en que un cliente hace POST en /pedidos, el sistema debe verificar en la base de datos si hay stock suficiente de cada producto.

        Manejo de Error: Si el usuario pide 5 unidades y solo hay 3, lanzar HTTPException 400 Bad Request indicando "Stock insuficiente para el producto X".

    Deducción de Inventario: Si la orden se procesa con éxito, el stock de los productos comprados debe reducirse automáticamente en la base de datos dentro de la misma transacción (db.commit()).

    Aislamiento de Datos por Token: Ningún endpoint (PUT, DELETE o GET privado) debe depender de que el usuario envíe su propio ID en el cuerpo JSON. La identidad y el rol (usuario_id, rol) deben extraerse siempre y únicamente del token JWT decodificado por seguridad.