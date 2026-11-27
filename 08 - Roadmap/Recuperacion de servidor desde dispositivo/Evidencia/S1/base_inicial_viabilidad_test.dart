// S1: inyección de fixtures en SQLite vacío. No es motor ni protocolo HTTP.
import 'package:flutter_test/flutter_test.dart';
import 'package:pos_flutter/application/commands/ventas/prepare_sale_adjustment.dart';
import 'package:pos_flutter/application/sync/models/sync_event.dart';
import 'package:pos_flutter/application/sync/payloads/abono_cliente_registrado_payload.dart';
import 'package:pos_flutter/data/repositories/customer_account_repository_impl.dart';
import 'file:///Users/benjamin/Projects/POS/pos_flutter/test/support/sale_adjustment_harness.dart';

// Simula solo materialización: no selección/validación de datos ni recuperación.
Future<void> injectFixtureRows(
  SaleAdjustmentHarness a,
  SaleAdjustmentHarness c,
) async {
  await c.db.customSelect('SELECT 1 FROM units').get();
  await c.db.transaction(() async {
    await c.db.customStatement('PRAGMA defer_foreign_keys = ON');
    for (final t in c.db.allTables) {
      await c.db.customStatement('DELETE FROM "${t.actualTableName}"');
    }
    for (final t in a.db.allTables) {
      final rows = await a.db
          .customSelect('SELECT * FROM "${t.actualTableName}" ORDER BY rowid')
          .get();
      for (final r in rows) {
        final keys = r.data.keys.map((k) => '"$k"').join(',');
        final marks = r.data.keys.map((_) => '?').join(',');
        await c.db.customStatement(
          'INSERT INTO "${t.actualTableName}" ($keys) VALUES ($marks)',
          r.data.values.toList(),
        );
      }
    }
  });
  expect(await c.db.customSelect('PRAGMA foreign_key_check').get(), isEmpty);
  expect(await c.snapshot(), await a.snapshot());
}

void main() {
  test(
    'S1 baseline medido: cliente vacío conserva pago/ajuste y continúa 34/33',
    () async {
      final a = await SaleAdjustmentHarness.create(),
          c = await SaleAdjustmentHarness.create();
      addTearDown(a.close);
      addTearDown(c.close);
      final fs =
          [
                'measured_first_33',
                'measured_second_34_not_33',
                'measured_final_exact_100',
              ]
              .map(
                (name) =>
                    adjustmentFixtures().firstWhere((f) => f['name'] == name),
              )
              .toList();
      await a.seed(fs.first);
      await a.execute(object(fs.first['payload']));
      final origin = await a.snapshot();
      await injectFixtureRows(a, c);
      final sale = (await c.db.select(c.db.sales).get()).single;
      final payment = (await c.db.select(c.db.salePayments).get()).single;
      final stock = (await c.db.select(c.db.inventoryBalances).get())
          .single
          .quantityOnHandAtomic;
      await c.execute(object(fs[1]['payload']));
      await c.execute(object(fs[2]['payload']));
      expect(
        (await c.db.select(c.db.saleAdjustments).get()).map(
          (r) => r.amountMinor,
        ),
        [33, 34, 33],
      );
      expect((await c.db.select(c.db.sales).get()).single, sale);
      expect((await c.db.select(c.db.salePayments).get()).single, payment);
      expect(
        (await c.db.select(c.db.inventoryBalances).get())
            .single
            .quantityOnHandAtomic,
        stock + 2,
      );
      expect(
        (await c.db.select(c.db.inventoryMovements).get()).where(
          (r) => r.movementType == 'sale_consumption',
        ),
        hasLength(1),
      );
      expect(await a.snapshot(), origin);
      expect(await c.db.select(c.db.eventRefs).get(), isEmpty);
    },
  );
  test(
    'S1 baseline crédito: conserva abono, devuelve remanente y recibe abono nuevo',
    () async {
      final a = await SaleAdjustmentHarness.create(),
          c = await SaleAdjustmentHarness.create();
      addTearDown(a.close);
      addTearDown(c.close);
      final f = adjustmentFixtures().firstWhere(
        (f) => f['name'] == 'credit_return_reduce_charge_no_refund',
      );
      await a.seed(f);
      await a.creditWithPayment(f);
      await a.execute(object(f['payload']));
      final origin = await a.snapshot();
      await injectFixtureRows(a, c);
      final sales = await c.db.select(c.db.sales).get(),
          credits = await c.db.select(c.db.creditSales).get();
      final payment = (await c.db.select(c.db.customerPayments).get()).single;
      final p = await PrepareSaleAdjustment(c.service(), c.cashStore)(
        saleId: object(f['payload'])['sale_id'] as String,
        expectedRevision: 1,
        voidSale: false,
        reason: 'Posterior al baseline',
        action: 'credit_reduction',
        selections: {
          object((object(f['original'])['lines'] as List).first)['sale_item_id']
              as String: (
            quantity: 1,
            destination: 'restock',
          ),
        },
      );
      expect(p.totalMinor, 500);
      await c.execute(p.toJson());
      final clienteId = object(f['original'])['cliente_id'] as String;
      expect(
        (await CustomerAccountRepositoryImpl(
          c.db,
        ).watchAccount(clienteId).first).balanceMinor,
        BigInt.from(500),
      );
      final abono = AbonoClienteRegistradoPayload(
        clienteId: clienteId,
        clienteEventId: object(f['original'])['cliente_event_id'] as String,
        amountMinor: 200,
        method: 'transfer',
        occurredAtMs: 1793300000000,
      );
      await c
          .events(c.handler.apply)
          .appendAndApply(
            SyncEvent(
              eventId: '00000000-0000-4000-8000-000000000980',
              aggregateType: AbonoClienteRegistradoPayload.aggregateType,
              aggregateId: '00000000-0000-4000-8000-000000000981',
              eventType: AbonoClienteRegistradoPayload.eventType,
              deviceId: 'terminal',
              userId: 'operator',
              baseVersion: 1,
              createdAtLocal: DateTime.fromMillisecondsSinceEpoch(
                abono.occurredAtMs,
                isUtc: true,
              ),
              payload: abono.toJson(),
            ),
            refs: abono.refs('00000000-0000-4000-8000-000000000981'),
          );
      expect(
        (await CustomerAccountRepositoryImpl(
          c.db,
        ).watchAccount(clienteId).first).balanceMinor,
        BigInt.from(700),
      );
      expect(await c.db.select(c.db.sales).get(), sales);
      expect(await c.db.select(c.db.creditSales).get(), credits);
      expect((await c.db.select(c.db.customerPayments).get()).first, payment);
      expect(
        await c.db.customSelect('PRAGMA foreign_key_check').get(),
        isEmpty,
      );
      expect(await a.snapshot(), origin);
      expect(await c.db.select(c.db.eventRefs).get(), isEmpty);
    },
  );
}
