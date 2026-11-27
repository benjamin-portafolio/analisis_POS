import 'package:sqlite3/sqlite3.dart';
void main() {
  final database = sqlite3.openInMemory();
  print(database.select('select sqlite_version() as version').single['version']);
  database.dispose();
}
