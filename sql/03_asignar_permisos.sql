-- 03. Conceder privilegios sobre la base de datos kanbanx al usuario remoto
GRANT ALL PRIVILEGES ON kanbanx.* TO 'kanbanx'@'%';

-- Aplicar los cambios de privilegios
FLUSH PRIVILEGES;
