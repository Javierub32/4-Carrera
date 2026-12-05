-- Una base de datos y un usuario por servicio (patrón BD por servicio).
-- Ningún servicio tiene permisos sobre la base de datos de otro.
CREATE USER monedero WITH PASSWORD 'monedero';
CREATE DATABASE monedero OWNER monedero;
