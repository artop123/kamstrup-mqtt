# Home Assistant Statistics Update

If you are migrating from an old energy meter, you may also need to move the historical statistics to the new entity.
In this example, the new sensor is `sensor.kamstrup_multical_energy`, and the old one is `sensor.old_meter`.

The updates are done by running SQL queries using the [SQLite Web add-on](https://github.com/hassio-addons/addon-sqlite-web).

**Important:** Always back up your database before proceeding.

## Remove all values from the new meter

```sql
DELETE FROM statistics
WHERE metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.kamstrup_multical_energy') 
```
       
```sql               
DELETE FROM statistics_short_term
WHERE    metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.kamstrup_multical_energy')
```

```sql
DELETE FROM statistics
WHERE metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.kamstrup_multical_energy_cost') 
```

```sql
DELETE FROM statistics_short_term
WHERE    metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.kamstrup_multical_energy_cost')
```

## Update data from the old sensor to the new entity

```sql
UPDATE or REPLACE statistics
SET    metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.kamstrup_multical_energy') 
WHERE  metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.old_meter')
```

```sql
UPDATE or REPLACE statistics_short_term
SET    metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.kamstrup_multical_energy')
WHERE  metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.old_meter')
```

## Update cost statistics from the old sensor to the new entity

You may need to add the new entity to the Energy Dashboard first to create the `sensor.kamstrup_multical_energy_cost` entity.

```sql
UPDATE or REPLACE statistics
SET    metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.kamstrup_multical_energy_cost') 
WHERE  metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.old_meter_cost')
```

```sql
UPDATE or REPLACE statistics_short_term
SET    metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.kamstrup_multical_energy_cost')
WHERE  metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.old_meter_cost')
```

## Optional: Unit conversion

If the old data uses a different unit, you may need to convert it.
In this example, the unit is changing from MWh to kWh, so we multiply the old values by 1000.

```sql
UPDATE statistics
SET state = state * 1000, sum = sum * 1000
WHERE  metadata_id = (SELECT id 
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.kamstrup_multical_energy')
```

```sql
UPDATE statistics_short_term
SET state = state * 1000, sum = sum * 1000
WHERE  metadata_id = (SELECT id
                      FROM   statistics_meta
                      WHERE  statistic_id = 'sensor.kamstrup_multical_energy')
```