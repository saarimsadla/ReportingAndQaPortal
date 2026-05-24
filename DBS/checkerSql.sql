-- select * from ytb_gen_screen;

-- select * from ytb_fuel_price;

-- select * from data_processing_log;

-- select * from exclude_from_cohort;

-- select * from hurs_cohort_details;

-- select * from hurs_customer_exclusion_types;

-- select * from hurs_customer_exclusions;

-- select * from hurs_runned_reports;

-- select * from login;

-- select * from logins_buildings_units;

-- select * from opwr_waves;

-- select * from points;

-- select * from points_expired;

-- select * from points_redeemed_or_transferred;

-- select * from segment_flags;

-- select * from sftp_data_log;

-- select * from sqft;

-- select * from timeline_items;

-- select * from vendors_plans_units;

-- select * from ytb_fuel_price;

select count(*) from ytb_gen_screen;

-- select * from ytb_gui_client;


 




	
  show full processlist;
           show open tables where in_use >0 ;
           SHOW TABLES FROM INFORMATION_SCHEMA LIKE 'INNODB%';
           --  WHERE trx_tables_locked > 0;
           -- kill '73006316';
           -- select CONCAT("KILL ",trx_mysql_thread_id,"; ") from information_schema.INNODB_TRX  WHERE trx_state = 'LOCK WAIT';
           -- SELECT user FROM mysql.user;
           SELECT COUNT(*) 
			FROM information_schema.tables 
			WHERE table_schema = 'ytbremsc_prod';
           -- kill '21189430';
 
           select * from information_schema.innodb_trx ;
           select * from extractAnalysis;
           select * from INFORMATION_SCHEMA.INNODB_LOCK_WAITS;
           select * from information_schema.INNODB_LOCKS
           ;-- where lower(lock_table) IN('bill_history_raw','utilbill_archive','vendors_plans_units','exclude_from_cohort','temp_xcel_opwr_stt_wse','temp_xcel_stt_wse_premise_id_owh','hurs_runned_cohorts','hurs_runned_controls','ytb_gui_client','logins_buildings_units','hurs_cohort_details');
			SELECT 
				trx_id,
				trx_started,
				SEC_TO_TIME(TIMESTAMPDIFF(SECOND, trx_started, NOW())) AS running_time_hhmmss,
				trx_mysql_thread_id,
                trx_operation_state,
				trx_query
			FROM 
				information_schema.innodb_trx;
           show engine innodb status;
           show processlist;
           -- to kill a mysql transaction
           SELECT Concat("kill ",trx_mysql_thread_id,";"),trx_mysql_thread_id, trx_state, trx_started, trx_query
			FROM information_schema.innodb_trx 
			where trx_state = "RUNNING" and trx_query like "%INSERT%"
			ORDER BY 'trx_started';
            select 
            distinct timeline_trigger_id, body_own 
            from timeline_items where timeline_trigger_id in (2536,2944,2967,3156,3176,3584,3672,3673);
            -- kill {trx_mysql_thread_id};
            -- kill '21784809';

 
           
SELECT 
    r.THREAD_ID AS requesting_thread_id,
    r.PROCESSLIST_ID AS requesting_process_id,
    r.PROCESSLIST_INFO AS requesting_query,
    b.THREAD_ID AS blocking_thread_id,
    b.PROCESSLIST_ID AS blocking_process_id,
    b.PROCESSLIST_INFO AS blocking_query,
    dl.LOCK_MODE AS lock_mode,
    dl.LOCK_TYPE AS lock_type,
    dl.OBJECT_SCHEMA AS lock_schema,
    dl.OBJECT_NAME AS lock_table,
    dl.INDEX_NAME AS lock_index,
    dl.LOCK_DATA AS lock_data
FROM 
    performance_schema.data_locks dl
    JOIN performance_schema.data_lock_waits dlw 
        ON dl.ENGINE_LOCK_ID = dlw.REQUESTING_ENGINE_LOCK_ID
    JOIN performance_schema.threads r
        ON dlw.REQUESTING_THREAD_ID = r.THREAD_ID
    JOIN performance_schema.threads b
        ON dlw.BLOCKING_THREAD_ID = b.THREAD_ID
WHERE 
    r.PROCESSLIST_INFO IS NOT NULL
    AND b.PROCESSLIST_INFO IS NOT NULL;

SELECT
  waiting_trx_id,
  waiting_pid,
  waiting_query,
  blocking_trx_id,
  blocking_pid,
  blocking_query
FROM sys.innodb_lock_waits;
 
COMMIT;













