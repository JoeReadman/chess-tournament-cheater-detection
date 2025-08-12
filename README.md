# Chess Tournament Cheater Detection

A one-time data processing and analysis pipeline designed to identify potential cheating in a chess tournament held on a chat site not designed for serious and moderated chess.  
Built with **Python**, **AWS Lambda**, **Amazon S3**, **Athena**, and the **Stockfish chess engine**.

## Project Overview
The project ingests raw chess game data provided by the site, processes it into a more useable and compact format, evaluates moves with the Stockfish engine, and aggregates results for analysis. Querying the processed data allowed us to highlight suspicious games, reducing the manual review workload from roughly 200 games to just 12–15. For these games, the output also included move lists in a format that could be easily copy–pasted into an analysis board.

While built for a casual chess environment that rarely requires moderation, this solution demonstrates a scalable, cloud-integrated approach to game integrity analysis.

## Architecture

**Services & Tools Used:**
- **Python** – data parsing, Stockfish analysis, CSV generation, file renaming troubleshoot
- **AWS Lambda** – automated move formatting script using JSON_Initial_Processing.py
- **Amazon S3** – three buckets used for raw, processed, and analysis data
- **Amazon Athena** – querying aggregated results to identify games for further review
- **Stockfish** – open-source chess engine executed locally for move evaluation, as its high computational demands made cloud execution impractical.

**Data Flow:**
1. **Ingestion**  
   - Downloaded raw game data from the site owner's S3 bucket using IAM role.
   - Uploaded to a dedicated **Raw Data** S3 bucket.

2. **Processing (AWS Lambda)**  
   - Lambda function transformed large JSON files into smaller, cleaner JSONs with engine readable move format.
   - Saved results to the **Processed Data** S3 bucket.

3. **Local Analysis (Python + Stockfish)**  
   - Local Python script read processed JSONs and evaluated moves with Stockfish.
   - Generated one combined CSV file per execution, containing game data and accuracy scores.
   - Uploaded CSVs to the **Analysis Data** S3 bucket.
   - Moved all processed files into an **archive folder** within the Processed bucket.

4. **Querying & Investigation**  
   - Used **Athena** to run SQL queries on the combined CSVs.
   - Used elo mapping table provided by the event organiser to join to game data.
   - Compared elo with accuracy scores and move count. Allowed for quick lookup by player name or specific game.
   - Investigated flagged games manually by copy-pasting moves into analysis board to be reviewed by experienced players assisting in the event.

## Key Features
- **Cloud-integrated pipeline** using multiple AWS services.
- **Automated data cleaning and transformation** via AWS Lambda and event trigger.
- **Chess engine integration** for objective performance scoring.
- **Efficient storage management** with file archiving.
- **Ad-hoc analysis** capability through Athena.

## Acknowledgements
Parts of JSON_Convert_And_Analysis.py were adapted from [asavis/chess_accuracy](https://github.com/asavis/chess_accuracy), used here under the terms of the [MIT License](https://opensource.org/licenses/MIT).

## Challenges & Solutions

- **Filenames and folder structure** – The raw game data was provided in many nested subfolders. Filenames were often the same between subfolders if both players were the same for a different game.
  **Solution:** Created JSON_Renamer.py to extract all JSON files, rename and relocate to a local folder, ready for S3 upload.

- **game_id causing issue in processed bucket** - On the event day, game_id was provided in a different form to previous tests and contained a "/". As game_id was used to construct the processed file name, the processed files were forced into subfolders within my processed bucket.
  **Solution** - replace function was used to replace unexpected characters with "_" within game_id when creating the target location for the files.

## Skills Demonstrated
- Cloud data engineering (AWS Lambda, S3, Athena)
- Python scripting for ETL processes
- Integration with external engines (Stockfish)
- Data transformation (JSON to CSV)
- SQL-based analytics
- Workflow automation
- Trouble shooting

## How to Run (Simplified Overview)
This pipeline was built for a specific dataset and architecture.  
To adapt it for another environment:
0. **(If required) Rename and extract JSONs from folders** Use JSON_Renamer.py with local input and output folders.
1. **Set up S3 buckets** For raw, processed, and analysis data. add archive folder to processed bucket.
2. **Deploy the Lambda function JSON_Initial_Processing.py** To process raw game data into smaller JSONs with readable notation. Replace buckets with your own.
3. **Upload raw JSON files into raw bucket** Ensure event trigger set up with lambda function. JSON files will be moved to processed bucket.
4. **Run JSON_Convert_And_Analysis.py locally** Replace buckets and stockfish location as required. Creates a new CSV in analysis bucket.
5. **Run steps 3 and 4 for each new batch of data** No files will be processed twice as processed files are moved to archive folder.
6. **Query CSVs in Athena** using the appropriate schema. Can be exported to excel as required. Moves column can be copy-pasted into chess.com analysis board for detailed review.

## Example Athena Query
```sql
select game_id, player, colour, cast(accuracy as decimal(5,2)) as accuracy, move_count, moves, elo
from game_analysis.player_accuracy a
left join elo_lookup el
on el.player_id = a.player
where move_count > 15
order by accuracy desc
limit 20
