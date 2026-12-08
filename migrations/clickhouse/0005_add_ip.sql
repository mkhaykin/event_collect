-- добавляем новую колонку ip
-- дефолт для старых данных (на момент миграции)
ALTER TABLE device_probes
ADD COLUMN IF NOT EXISTS ip IPv4 DEFAULT '127.0.0.1';

-- очищаем дефолт после наката миграции
ALTER TABLE device_probes
MODIFY COLUMN ip IPv4;
