-- Delete device rows that have no serial number and that nothing references.
-- ipdevpoll finds devices by serial number or through the rows that
-- reference them, so it can never match such a row again. Its system plugin
-- used to leave one behind on every inventory run, for devices without
-- ENTITY-MIB support.
--
-- Every foreign key to device cascades on delete, so a row that is still
-- referenced, even only by alert history, must be kept.
DELETE FROM device d
WHERE d.serial IS NULL
  AND NOT EXISTS (SELECT 1 FROM module m WHERE m.deviceid = d.deviceid)
  AND NOT EXISTS (SELECT 1 FROM netboxentity e WHERE e.deviceid = d.deviceid)
  AND NOT EXISTS (SELECT 1 FROM powersupply_or_fan p WHERE p.deviceid = d.deviceid)
  AND NOT EXISTS (SELECT 1 FROM alertq a WHERE a.deviceid = d.deviceid)
  AND NOT EXISTS (SELECT 1 FROM alerthist h WHERE h.deviceid = d.deviceid)
  AND NOT EXISTS (SELECT 1 FROM eventq q WHERE q.deviceid = d.deviceid);
