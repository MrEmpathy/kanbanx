-- 03. Conceder privilegios sobre la base de datos kanbanx al usuario remoto
GRANT ALL PRIVILEGES ON kanbanx.* TO 'kanbanx'@'%';

-- Base de datos temporal que crea Django al ejecutar "python manage.py test"
GRANT ALL PRIVILEGES ON test_kanbanx.* TO 'kanbanx'@'%';

-- Aplicar los cambios de privilegios
FLUSH PRIVILEGES;
