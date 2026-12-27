000570-etl-01	/* ETL queue_mpmc_mutex is not here, its lock (etl::mutex, a spin lock) is for threads and cores, not an interrupt */
000570-etl-02	extern const rb_adapter adapter_etl_lockable;
004050	    { "ETL queue_spsc_isr", &adapter_etl_isr, "spsc", 1 },
004060	    { "ETL queue_spsc_atomic", &adapter_etl_atomic, "spsc", 1 },
004070	    { "ETL queue_spsc_locked", &adapter_etl_locked, "spsc", 1 },
004430	    { "ETL queue_lockable + PRIMASK lock", &adapter_etl_lockable, "spsc", 1 },   /* one producer, one consumer: queue_lockable.h:270 */
