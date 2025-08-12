import os
import shutil

source_folder = 'GamesJSON' #EXAMPLE PATH. REPLACE
target_folder = 'GamesJSON_Processed' #EXAMPLE PATH. REPLACE

for root, dirs, files in os.walk(source_folder):
    for file in files:
        if file.endswith('.json'):
            source_path = os.path.join(root, file)
            relative_path = os.path.relpath(root, source_folder)

            #replace path separators with underscores - note that this could cause identical names in rare instances. not relevent for my batch.
            prefix = relative_path.replace(os.sep, '_')

            #create new file name
            new_name = f"{prefix}_{file}" if prefix != '.' else file

            target_path = os.path.join(target_folder, new_name)

            #copy file to target
            shutil.copy2(source_path, target_path)

print('File processing complete!')