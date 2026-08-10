# P21 Validation Automation -- Unit Test Plan

## Project Information

  -----------------------------------------------------------------------
  Item                         Details
  ---------------------------- ------------------------------------------
  Project                      P21 Validation Automation

  Test Type                    Unit Testing

  Framework                    Pytest

  Mock Library                 unittest.mock

  Coverage Tool                pytest-cov

  Scope                        Unit testing of individual modules

  Out of Scope                 Pinnacle21 CLI execution, Java execution,
                               Integration testing
  -----------------------------------------------------------------------

------------------------------------------------------------------------

# Module 1 -- Batch Manager (`batch_manager.py`)

  --------------------------------------------------------------------------------------------------------------------------
  TC ID  Function                     Test Scenario    Test Data / Setup                Expected Result       Mock Required
  ------ ---------------------------- ---------------- -------------------------------- --------------------- --------------
  TC01   `__init__()`                 Verify           Instantiate `BatchManager()`     `DATA_FOLDER`,        No
                                      BatchManager     without parameters               `RUN_MODE`, and       
                                      initializes with                                  `SINGLE_BATCH` are    
                                      default                                           assigned correctly    
                                      configuration                                                           
                                      values                                                                  

  TC02   `__init__()`                 Verify           `BatchManager(run_mode="all")`   `run_mode` should be  No
                                      user-supplied                                     `"all"`               
                                      `run_mode`                                                              
                                      overrides                                                               
                                      default                                                                 
                                      configuration                                                           

  TC03   `__init__()`                 Verify           `BatchManager(batch="B01_DM")`   `single_batch` should No
                                      user-supplied                                     be `"B01_DM"`         
                                      batch name                                                              
                                      overrides                                                               
                                      `SINGLE_BATCH`                                                          

  TC04   `get_batches()`              Verify single    Create temporary batch folder    List containing only  "Yes"
                                      execution mode                                    one batch is returned (`tmp_path`)
                                      returns only the                                                        
                                      selected batch                                                          

  TC05   `get_batches()`              Verify all       Create multiple batch folders    List of all batch     "Yes"
                                      execution mode                                    folders is returned   (`tmp_path`)
                                      returns every                                                           
                                      available batch                                                         

  TC06   `get_batches()`              Verify exception Non-existing batch               `FileNotFoundError`   "Yes"
                                      when selected                                     raised                
                                      batch does not                                                          
                                      exist                                                                   

  TC07   `get_dirty_folder()`         Verify dirty     Dirty folder with CSV files      Dirty folder path     "Yes"
                                      folder is                                         returned              
                                      returned when                                                           
                                      CSV files exist                                                         

  TC08   `get_dirty_folder()`         Verify exception No dirty folder                  `FileNotFoundError`   "Yes"
                                      when dirty                                        raised                
                                      folder is                                                               
                                      missing                                                                 

  TC09   `get_dirty_folder()`         Verify exception Empty dirty folder               `FileNotFoundError`   "Yes"
                                      when dirty                                        raised                
                                      folder contains                                                         
                                      no CSV files                                                            

  TC10   `get_report_folder()`        Verify report    Missing report folder            Folder created        "Yes"
                                      folder is                                         successfully          
                                      created if it                                                           
                                      does not exist                                                          

  TC11   `get_report_folder()`        Verify existing  Existing report folder           Folder path returned  "Yes"
                                      report folder is                                                        
                                      returned                                                                

  TC12   `get_next_run_id()`          Verify first run Empty report folder              `Run1` returned       "Yes"
                                      returns `Run1`                                                          

  TC13   `get_next_run_id()`          Verify next run  Reports: Run1, Run2, Run5        `Run6` returned       "Yes"
                                      number is                                                               
                                      generated                                                               
                                      correctly                                                               

  TC14   `get_next_run_id()`          Verify invalid   Mixed valid and invalid          Only valid Run IDs    "Yes"
                                      filenames are    filenames                        considered            
                                      ignored                                                                 

  TC15   `get_output_report_path()`   Verify report    Batch `B01_DM`                   `P21_B01_Run1.xlsx`   "Yes"
                                      filename format                                   generated             

  TC16   `get_batch_info()`           Verify complete  Valid batch folder               Dictionary contains   "Yes"
                                      batch                                             all required keys     
                                      information                                                             
                                      dictionary                                                              
  --------------------------------------------------------------------------------------------------------------------------

------------------------------------------------------------------------

# Module 2 -- Validator (`validator.py`)

  --------------------------------------------------------------------------------------------------
  TC ID  Function               Test Scenario Test Data / Setup    Expected       Mock Required
                                                                   Result         
  ------ ---------------------- ------------- -------------------- -------------- ------------------
  TC17   `build_command()`      Verify        Sample source folder Command list   No
                                Pinnacle21    and output file      contains all   
                                CLI command                        required       
                                is                                 parameters     
                                constructed                                       
                                correctly                                         

  TC18   `save_console_log()`   Verify        Sample stdout and    Log file       `open()`
                                console log   stderr               created        
                                file is                            successfully   
                                created                                           

  TC19   `validate()`           Verify        Mock                 Success        `subprocess.run`
                                successful    `subprocess.run()`   response       
                                validation    success              returned       

  TC20   `validate()`           Verify        Mock CLI error       Failure        `subprocess.run`
                                validation                         response       
                                failure                            returned       

  TC21   `validate()`           Verify        Raise                Timeout        `subprocess.run`
                                timeout       `TimeoutExpired`     response       
                                handling                           returned       

  TC22   `validate()`           Verify        Raise generic        Failure        `subprocess.run`
                                unexpected    exception            response       
                                exception                          returned       
                                handling                                          

  TC23   `validate()`           Verify        Mock missing report  Validation     "Yes"
                                behavior when                      marked as      
                                report file                        failed         
                                is not                                            
                                created                                           

  TC24   `validate()`           Verify report Mock report file     Correct report `Path.stat`
                                size is       size                 size returned  
                                calculated                                        
                                correctly                                         
  --------------------------------------------------------------------------------------------------

------------------------------------------------------------------------

# Module 3 -- Timer (`timer.py`)

  ------------------------------------------------------------------------------------------
  TC ID  Function              Test         Test Data /      Expected       Mock Required
                               Scenario     Setup            Result         
  ------ --------------------- ------------ ---------------- -------------- ----------------
  TC25   `StepTimer.start()` / Verify       Mock timer       Elapsed time   `perf_counter`
         `stop()`              elapsed time values           \> 0           
                               after start                                  
                               and stop                                     

  TC26   `StepTimer.stop()`    Verify stop  New object       Returns `0.0`  No
                               without                                      
                               start                                        

  TC27   `Timer.reset()`       Verify reset Mock timer       Elapsed time   `perf_counter`
                               updates                       restarts       
                               timer                                        

  TC28   `elapsed_str`         Verify       Mock timer       Returns value  `perf_counter`
                               formatted                     like `1.25s`   
                               elapsed                                      
                               string                                       
  ------------------------------------------------------------------------------------------

------------------------------------------------------------------------

# Module 4 -- Logger (`logger.py`)

  --------------------------------------------------------------------------------------
  TC ID  Function        Test         Test Data /      Expected Result   Mock Required
                         Scenario     Setup                              
  ------ --------------- ------------ ---------------- ----------------- ---------------
  TC29   `_write()`      Verify       Sample message   `logger.info()`   `logger.info`
                         formatted                     called            
                         log message                                     

  TC30   `separator()`   Verify       None             Separator logged  `logger.info`
                         separator                                       
                         line is                                         
                         logged                                          

  TC31   `section()`     Verify       Title            Section formatted `logger.info`
                         section                       correctly         
                         heading is                                      
                         logged                                          

  TC32   `subitem()`     Verify       Text             Bullet logged     `logger.info`
                         bullet item                                     
                         logging                                         

  TC33   `info()`        Verify INFO  Message          Logged            `logger.info`
                         message                       successfully      

  TC34   `success()`     Verify       Message          Logged            `logger.info`
                         SUCCESS                       successfully      
                         message                                         

  TC35   `warning()`     Verify       Message          Logged            `logger.info`
                         WARNING                       successfully      
                         message                                         

  TC36   `error()`       Verify ERROR Message          Logged            `logger.info`
                         message                       successfully      

  TC37   `start_run()`   Verify       None             Execution ID      `logger.info`
                         execution                     returned          
                         start                                           
                         logging                                         

  TC38   `end_run()`     Verify       None             Completion logged `logger.info`
                         execution                                       
                         completion                                      
                         logging                                         
  --------------------------------------------------------------------------------------

------------------------------------------------------------------------

# Module 5 -- Main (`main.py`)

  -------------------------------------------------------------------------------------------------------
  TC ID  Function   Test Scenario         Test Data / Setup                   Expected       Mock
                                                                              Result         Required
  ------ ---------- --------------------- ----------------------------------- -------------- ------------
  TC39   `main()`   Verify execution when Mock all configuration paths        Processing     "Yes"
                    configuration is                                          starts         
                    valid                                                     successfully   

  TC40   `main()`   Verify behavior when  Mock `JAVA_EXE.exists()`            Execution      "Yes"
                    Java executable is                                        stops          
                    missing                                                                  

  TC41   `main()`   Verify behavior when  Mock `P21_JAR.exists()`             Execution      "Yes"
                    P21 JAR is missing                                        stops          

  TC42   `main()`   Verify successful     Mock `BatchManager` and             Success        "Yes"
                    batch validation      `P21Validator`                      counters       
                                                                              updated        

  TC43   `main()`   Verify failed batch   Validator returns failure           Failure        "Yes"
                    validation                                                counter        
                                                                              updated        

  TC44   `main()`   Verify exception      Raise exception                     Error logged   "Yes"
                    handling when batch                                                      
                    processing fails                                                         

  TC45   `main()`   Verify                `CONTINUE_ON_BATCH_FAILURE=True`    Remaining      "Yes"
                    continue-on-failure                                       batches        
                    functionality                                             processed      

  TC46   `main()`   Verify                `CONTINUE_ON_BATCH_FAILURE=False`   Exception      "Yes"
                    stop-on-failure                                           propagated     
                    functionality                                                            

  TC47   `main()`   Verify automation     Mock successful execution           Summary        "Yes"
                    summary generation                                        displays       
                                                                              correct        
                                                                              statistics     
  -------------------------------------------------------------------------------------------------------

------------------------------------------------------------------------

# Summary

  Module            Number of Test Cases
  --------------- ----------------------
  Batch Manager                       16
  Validator                            8
  Timer                                4
  Logger                              10
  Main                                 9
  **Total**                       **47**
