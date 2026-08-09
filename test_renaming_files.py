import os
import sys
from datetime import datetime

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")


def get_folder_path(prompt):
    raw_path = input(prompt).strip()
    return raw_path.strip('"\'')


def batch_rename_sequential():

    folder_path = get_folder_path("What's your folder path?: ")

    if not os.path.isdir(folder_path):
        print(f"Folder not found. Python looked for: {folder_path}")
        return

    base_name = input("What base name do you prefer?: ").strip()

    if not base_name:
        print("Base name cannot be empty.")
        return

    extension = input(
        "What is the extension of your files? (e.g., .jpg): "
    ).strip()

    if not extension:
        print("Extension cannot be empty.")
        return

    if not extension.startswith("."):
        extension = "." + extension

    number_input = input(
        "How many files do you wish to rename? (Press Enter for all): "
    ).strip()

    if number_input == "":
        digit_count = 3
        max_files = None

    elif number_input.isdigit() and int(number_input) > 0:
        digit_count = len(number_input)
        max_files = int(number_input)

    else:
        print("Invalid number. Please enter a positive whole number.")
        return

    matching_files = []

    for filename in sorted(os.listdir(folder_path)):
        file_path = os.path.join(folder_path, filename)

        if filename == "rename_logs":
            continue

        if os.path.isdir(file_path):
            continue

        if filename.lower().endswith(extension.lower()):
            matching_files.append(filename)

    if not matching_files:
        print("No matching files found in this folder.")
        return

    if max_files is not None:
        matching_files = matching_files[:max_files]

    wanted_number_of_files = len(matching_files)

    rename_plan = []

    for count, filename in enumerate(matching_files, start=1):
        new_filename = f"{base_name}_{count:0{digit_count}d}{extension}"

        rename_plan.append((filename, new_filename))

    conflicts = []

    for old_name, new_name in rename_plan:
        # Skip if the name isn't changing
        if old_name == new_name:
            continue

        new_file_path = os.path.join(folder_path, new_name)

        if os.path.exists(new_file_path):
            conflicts.append(new_name)

    if conflicts:
        print("\n" + "=" * 50)
        print("RENAME CANCELLED")
        print("=" * 50)

        print("\nThe following target names already exist:")

        for filename in conflicts:
            print(f"  - {filename}")

        print(
            "\nNo files were changed."
            "\nPlease choose a different base name or remove the conflicts."
        )

        return

    print("\nPREVIEW: Files that will be renamed:")
    print("-" * 50)

    for old_name, new_name in rename_plan[:5]:
        print(f"  {old_name} -> {new_name}")

    if wanted_number_of_files > 5:
        print(
            f"  ... and {wanted_number_of_files - 5} more file(s)"
        )

    print("-" * 50)
    print(f"Total files to rename: {wanted_number_of_files}")

    confirm = input(
        "\nProceed with rename? (yes/no): "
    ).strip().lower()

    if confirm != "yes":
        print("Cancelled. No changes were made.")
        return

    logs_folder = os.path.join(folder_path, "rename_logs")
    os.makedirs(logs_folder, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    log_file_path = os.path.join(
        logs_folder,
        f"rename_log_{timestamp}.txt"
    )

    renamed_count = 0
    skipped_count = 0

    print("\nRenaming files...")  # FIX: Added progress message

    with open(log_file_path, "w", encoding="utf-8") as log_file:

        log_file.write("RENAME HISTORY LOG\n")
        log_file.write("==================\n\n")
        log_file.write(
            f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        )

        for old_name, new_name in rename_plan:

            old_file = os.path.join(folder_path, old_name)
            new_file = os.path.join(folder_path, new_name)

            try:
                # Skip if no change needed
                if old_name == new_name:
                    print(f"{old_name} -> (no change needed)")
                    continue

                if os.path.exists(new_file):
                    print(
                        f"Skipped {old_name}: "
                        f"target '{new_name}' already exists."
                    )

                    skipped_count += 1
                    continue

                os.rename(old_file, new_file)

                log_file.write(
                    f"PREVIOUS: {old_name}  -->  NEW: {new_name}\n"
                )

                renamed_count += 1

                # FIX: Added check for wanted_number_of_files > 0
                if wanted_number_of_files > 0 and (
                    renamed_count % 10 == 0
                    or renamed_count == wanted_number_of_files
                ):
                    print(
                        f"Progress: "
                        f"{renamed_count}/{wanted_number_of_files} "
                        f"files renamed"
                    )

            except PermissionError:
                print(
                    f"Skipped {old_name}: permission denied."
                )
                skipped_count += 1

            except OSError as error:
                print(
                    f"Skipped {old_name}: {error}"
                )
                skipped_count += 1

    print("\n" + "=" * 50)
    print("RENAME COMPLETE")
    print("=" * 50)

    print(f"Successfully renamed: {renamed_count}")

    if skipped_count > 0:
        print(f"Skipped: {skipped_count}")

    print(f"History log saved to: {log_file_path}")

    input("\nPress Enter to return to the main menu...")


def undo_rename():

    folder_path = get_folder_path(
        "Enter the main folder path: "
    )

    if not os.path.isdir(folder_path):
        print("Folder not found.")
        return

    logs_folder = os.path.join(
        folder_path,
        "rename_logs"
    )

    if not os.path.exists(logs_folder):
        print(
            "Error: No 'rename_logs' folder found "
            "in this directory."
        )
        return

    logs = sorted(
        [
            f
            for f in os.listdir(logs_folder)
            if f.startswith("rename_log_")
            and f.endswith(".txt")
        ]
    )

    if not logs:
        print(
            "No log files found in the 'rename_logs' folder."
        )
        return

    print("\nAvailable logs:")

    for i, log in enumerate(logs, 1):

        log_path = os.path.join(
            logs_folder,
            log
        )

        size = os.path.getsize(log_path)

        print(
            f"  {i}. {log} ({size} bytes)"
        )

    choice = input(
        "\nChoose a log number to undo: "
    ).strip()

    try:
        selected_index = int(choice) - 1
        log_file_path = os.path.join(
            logs_folder,
            logs[selected_index]
        )

    except (ValueError, IndexError):

        print("Invalid choice. Cancelling.")
        return

    if not os.path.exists(log_file_path):
        print(
            f"Error: Log file not found at: "
            f"{log_file_path}"
        )
        return

    print(
        "\nReading history log and reversing "
        "file names...\n"
    )

    with open(
        log_file_path,
        "r",
        encoding="utf-8"
    ) as log:

        lines = log.readlines()

    restored_count = 0
    skipped_count = 0

    for line in lines:

        if (
            "PREVIOUS:" in line
            and "-->  NEW:" in line
        ):

            parts = line.split(
                "-->  NEW:",
                1
            )

            current_name = parts[1].strip()

            original_name = (
                parts[0]
                .replace("PREVIOUS:", "")
                .strip()
            )

            # Skip if the names are the same (no change)
            if current_name == original_name:
                continue

            current_file_path = os.path.join(
                folder_path,
                current_name
            )

            original_file_path = os.path.join(
                folder_path,
                original_name
            )

            if os.path.exists(current_file_path):

                if os.path.exists(original_file_path):

                    print(
                        f"Conflict: Cannot restore "
                        f"'{original_name}', "
                        f"file already exists."
                    )

                    skipped_count += 1
                    continue

                try:

                    os.rename(
                        current_file_path,
                        original_file_path
                    )

                    print(
                        f"Restored: "
                        f"{current_name} -> "
                        f"{original_name}"
                    )

                    restored_count += 1

                except PermissionError:

                    print(
                        f"Skipped: Permission denied "
                        f"for '{current_name}'."
                    )

                    skipped_count += 1

                except OSError as error:

                    print(
                        f"Skipped '{current_name}': "
                        f"{error}"
                    )

                    skipped_count += 1

            else:

                print(
                    f"Skipped: Could not find "
                    f"'{current_name}'"
                )

                skipped_count += 1

    print("\n" + "=" * 50)
    print("UNDO COMPLETE")
    print("=" * 50)

    print(
        f"Successfully restored: "
        f"{restored_count} files"
    )

    if skipped_count > 0:
        print(
            f"Skipped: {skipped_count} files"
        )

    if restored_count > 0 and skipped_count == 0:

        os.remove(log_file_path)

        print(
            f"Log file removed: "
            f"{os.path.basename(log_file_path)}"
        )

    elif restored_count > 0 and skipped_count > 0:

        print(
            "Log file kept because some files "
            "could not be restored."
        )

    else:

        print(
            "Log file kept because no files "
            "were restored."
        )

    input(
        "\nPress Enter to return to the main menu..."
    )


while True:

    print("\n" + "=" * 30)
    print("      SMART FILE RENAMER      ")
    print("=" * 30)

    print("1. Rename Files Sequentially")
    print("2. Undo a Rename Session")
    print("3. Exit Program")

    choice = input(
        "\nChoose an option (1-3): "
    ).strip()

    if choice == "1":

        batch_rename_sequential()

    elif choice == "2":

        undo_rename()

    elif choice == "3":

        print("\nExiting program.")
        break

    else:

        print(
            "\nInvalid option. "
            "Please enter 1, 2, or 3."
        )