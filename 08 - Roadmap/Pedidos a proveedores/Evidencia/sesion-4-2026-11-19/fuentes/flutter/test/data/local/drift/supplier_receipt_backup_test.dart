import 'dart:io';
import 'package:crypto/crypto.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:pos_flutter/application/config/app_config.dart';
import 'package:pos_flutter/application/recovery/recovery_cancellation.dart';
import 'package:pos_flutter/data/local/backup/database_restore_service.dart';
import 'package:pos_flutter/data/local/drift/app_database.dart';
import 'package:pos_flutter/data/local/recovery/drift_recovery_snapshot_source.dart';
import '../../../support/product_supplier_harness.dart';
import '../../../support/supplier_order_harness.dart';
import '../../../application/commands/proveedores/supplier_receipt_local_test.dart'
    show confirmedOrder, receipt;

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  for (final mode in AppMode.values) {
    test(
      'Recepción real: backup/restore por staging conserva conjunto y modo ${mode.name}',
      () async {
        final dir = await Directory.systemTemp.createTemp('receipt-backup-');
        TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
            .setMockMethodCallHandler(
              const MethodChannel('plugins.flutter.io/path_provider'),
              (_) async => dir.path,
            );
        final h = ProductSupplierHarness(database: AppDatabase(), mode: mode);
        try {
          final id = await confirmedOrder(h), c = await receipt(h, id, 3);
          await h.orders.receive(c);
          final snapshot = await DriftRecoverySnapshotSource(h.db).capture(
            privateDirectory: Directory('${dir.path}/capture'),
            mode: mode,
            deviceId: h.tracking.context.deviceId,
            appRevision: 'supplier-S4',
            cancellation: RecoveryCancellation(),
          );
          final backup = await snapshot.file.copy('${dir.path}/backup.sqlite');
          snapshot.close();
          final tables = [
            'supplier_orders',
            'supplier_order_items',
            'supplier_receipts',
            'supplier_receipt_items',
            'inventory_movements',
            'inventory_balances',
            'events',
            'event_refs',
          ];
          final before = {
            for (final t in tables)
              t:
                  (await h.db
                          .customSelect('SELECT * FROM $t ORDER BY rowid')
                          .get())
                      .map((r) => r.data)
                      .toList(),
          };
          await h.orders.receive(await receipt(h, id, 1));
          await DriftDatabaseRestoreService(db: h.db).restoreSnapshot(
            backup,
            sha256: sha256.convert(await backup.readAsBytes()).toString(),
          );
          final restored = AppDatabase();
          try {
            for (final t in tables) {
              expect(
                (await restored
                        .customSelect('SELECT * FROM $t ORDER BY rowid')
                        .get())
                    .map((r) => r.data)
                    .toList(),
                before[t],
                reason: t,
              );
            }
            expect(
              (await restored.select(restored.supplierOrders).get())
                  .single
                  .status,
              'partial',
            );
            expect(
              (await restored.select(restored.inventoryBalances).get())
                  .single
                  .quantityOnHandAtomic,
              6,
            );
          } finally {
            await restored.close();
          }
        } finally {
          await h.dispose();
          TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
              .setMockMethodCallHandler(
                const MethodChannel('plugins.flutter.io/path_provider'),
                null,
              );
          await dir.delete(recursive: true);
        }
      },
    );
  }
}
