-- -----------------------------------------------------
-- Script de creación de base de datos para el chatbot
-- Nombre BD: `luis11_chat-bot`
-- Requisitos: MySQL 8.0+, codificación UTF-8 (utf8mb4), colación utf8mb4_unicode_ci
-- Contenido: Tablas `usuarios`, `conversaciones`, `configuraciones`, índices y claves foráneas
-- -----------------------------------------------------

-- Ajustes de sesión (opcional pero recomendado)
SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci;
SET @OLD_SQL_MODE := @@SQL_MODE;
SET SQL_MODE = 'STRICT_ALL_TABLES,NO_ENGINE_SUBSTITUTION';

-- 1) Creación de la base de datos con codificación y colación requeridas
CREATE DATABASE IF NOT EXISTS `luis11_chat-bot`
  CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_unicode_ci;

USE `luis11_chat-bot`;

-- 2) Tabla: usuarios
-- Finalidad: Almacena la información básica de los usuarios del chatbot
-- Relación: Es tabla padre de `conversaciones` y `configuraciones`
-- Campos:
--   id           -> PK autonumérica
--   username     -> Alias único del usuario (índice único)
--   email        -> Correo del usuario (índice único, opcional)
--   estado       -> Estado de la cuenta: activo/inactivo/bloqueado
--   metadata     -> Información adicional en formato JSON (opcional)
--   created_at   -> Fecha de creación
--   updated_at   -> Última actualización
CREATE TABLE IF NOT EXISTS `usuarios` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identificador único del usuario',
  `username` VARCHAR(50) NOT NULL COMMENT 'Alias único del usuario en el chatbot',
  `email` VARCHAR(255) NULL COMMENT 'Correo electrónico del usuario (opcional)',
  `estado` ENUM('activo','inactivo','bloqueado') NOT NULL DEFAULT 'activo' COMMENT 'Estado de la cuenta del usuario',
  `metadata` JSON NULL COMMENT 'Atributos adicionales en formato JSON',
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Fecha de creación del registro',
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Fecha de última actualización del registro',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_usuarios_username` (`username`),
  UNIQUE KEY `uq_usuarios_email` (`email`),
  KEY `idx_usuarios_estado` (`estado`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Usuarios del chatbot';

-- 3) Tabla: conversaciones
-- Finalidad: Registra los diálogos (transcripción) entre cada usuario y el bot.
-- Diseño: Se almacena la transcripción completa en JSON (array de mensajes). Para búsquedas, se incluye un campo de texto resumen con índice FULLTEXT.
-- Relación: FK a `usuarios(id)` con ON DELETE CASCADE para mantener integridad referencial.
-- Campos:
--   id             -> PK autonumérica
--   usuario_id     -> FK a usuarios.id
--   session_id     -> Identificador de sesión (UUID/otro). Único si se usa.
--   titulo         -> Título opcional de la conversación
--   resumen        -> Texto libre para búsquedas rápidas (FULLTEXT)
--   contenido      -> Transcripción completa en JSON (array de objetos {role, content, timestamp, ...})
--   tokens_usados  -> Métrica opcional (si aplica a LLM)
--   created_at     -> Fecha de inicio
--   updated_at     -> Última modificación
CREATE TABLE IF NOT EXISTS `conversaciones` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identificador único de la conversación',
  `usuario_id` BIGINT UNSIGNED NOT NULL COMMENT 'Usuario asociado a la conversación',
  `session_id` CHAR(36) NULL COMMENT 'Identificador de sesión (UUID). Puede ser NULL si no aplica',
  `titulo` VARCHAR(150) NULL COMMENT 'Título descriptivo de la conversación (opcional)',
  `resumen` TEXT NULL COMMENT 'Resumen libre para facilitar búsquedas y listados',
  `contenido` JSON NOT NULL COMMENT 'Transcripción completa del diálogo en formato JSON',
  `tokens_usados` INT UNSIGNED NULL COMMENT 'Métrica opcional de tokens/uso en la conversación',
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Fecha de inicio de la conversación',
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Fecha de última modificación de la conversación',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_conversaciones_session_id` (`session_id`),
  KEY `idx_conversaciones_usuario_id_created_at` (`usuario_id`, `created_at`),
  FULLTEXT KEY `ft_conversaciones_resumen` (`resumen`),
  CONSTRAINT `fk_conversaciones_usuario`
    FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Registro de diálogos entre usuarios y el bot';

-- 4) Tabla: configuraciones
-- Finalidad: Parámetros de funcionamiento del chatbot. Pueden ser globales (usuario_id NULL) o específicas por usuario.
-- Relación: FK opcional a `usuarios(id)`; si el valor es NULL, la configuración es global.
-- Integridad: Índice único (usuario_id, clave) para evitar duplicados por clave y usuario.
-- Campos:
--   id           -> PK autonumérica
--   usuario_id   -> FK opcional a usuarios.id
--   clave        -> Nombre de la configuración (p. ej. 'temperatura_modelo')
--   valor        -> Valor de la configuración en JSON (opcional)
--   valor_texto  -> Valor en texto plano cuando no se requiere JSON
--   activa       -> Indicador lógico de si la configuración está activa (1) o no (0)
--   created_at   -> Fecha de creación
--   updated_at   -> Última actualización
CREATE TABLE IF NOT EXISTS `configuraciones` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'Identificador único de la configuración',
  `usuario_id` BIGINT UNSIGNED NULL COMMENT 'Usuario al que aplica; NULL para configuración global',
  `clave` VARCHAR(100) NOT NULL COMMENT 'Nombre/clave de la configuración',
  `valor` JSON NULL COMMENT 'Valor de la configuración en formato JSON (opcional)',
  `valor_texto` VARCHAR(1000) NULL COMMENT 'Valor en texto plano (opcional)',
  `activa` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '1=activa, 0=inactiva',
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Fecha de creación del registro',
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Fecha de última actualización del registro',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_config_usuario_clave` (`usuario_id`, `clave`),
  KEY `idx_config_usuario_id` (`usuario_id`),
  CONSTRAINT `fk_configuraciones_usuario`
    FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CHECK ((`valor` IS NOT NULL) OR (`valor_texto` IS NOT NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Parámetros de funcionamiento del chatbot (globales o por usuario)';

-- 5) Documentación de relaciones entre tablas:
--   usuarios (1) ----- (N) conversaciones
--     - fk_conversaciones_usuario: ON DELETE CASCADE, ON UPDATE CASCADE
--   usuarios (1) ----- (N) configuraciones
--     - fk_configuraciones_usuario: ON DELETE CASCADE, ON UPDATE CASCADE
--   Nota: configuraciones.usuario_id puede ser NULL, lo que indica una configuración global.

-- 6) Privilegios mínimos recomendados
-- Sustituye 'chatbot_user', 'chatbot_pass' y el host según tu entorno.
-- Si ya tienes un usuario de aplicación, puedes omitir CREATE USER y solo GRANT.
-- ¡Atención! No ejecutes CREATE USER/GRANT en producción sin revisar políticas de seguridad.
-- CREATE USER IF NOT EXISTS 'chatbot_user'@'localhost' IDENTIFIED BY 'chatbot_pass';
-- GRANT CREATE, SELECT, INSERT, UPDATE, DELETE ON `luis11_chat-bot`.* TO 'chatbot_user'@'localhost';
-- FLUSH PRIVILEGES;

-- 7) Restaurar SQL_MODE (opcional)
SET SQL_MODE = @OLD_SQL_MODE;