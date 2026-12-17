-- Index the foreign key columns that reference device and lack an index.
-- All these keys cascade on delete. Without an index, deleting one device
-- row means a sequential scan of each referencing table.
-- netboxentity.deviceid was already indexed by sc.05.17.0005.
CREATE INDEX IF NOT EXISTS alerthist_deviceid_btree
  ON alerthist (deviceid) WHERE deviceid IS NOT NULL;
CREATE INDEX IF NOT EXISTS alertq_deviceid_btree
  ON alertq (deviceid) WHERE deviceid IS NOT NULL;
CREATE INDEX IF NOT EXISTS eventq_deviceid_btree
  ON eventq (deviceid) WHERE deviceid IS NOT NULL;
-- module.deviceid is NOT NULL, so this index needs no condition.
CREATE INDEX IF NOT EXISTS module_deviceid_btree
  ON module (deviceid);
CREATE INDEX IF NOT EXISTS powersupply_or_fan_deviceid_btree
  ON powersupply_or_fan (deviceid) WHERE deviceid IS NOT NULL;
