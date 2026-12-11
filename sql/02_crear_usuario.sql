-- 02. Crear el usuario remoto que usará Django para conectarse
-- '%' permite la conexión desde cualquier host.
-- Reemplazar 'mi_password' por la contraseña definida en DB_PASSWORD del archivo .env
CREATE USER IF NOT EXISTS 'kanbanx'@'%' IDENTIFIED BY 'mi_password';
