import { FlatList, View, Text, StyleSheet, RefreshControl } from "react-native";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Colors } from "@/constants/colors";
import { formatRub } from "@/lib/utils";

const STATUS_COLOR: Record<string, string> = {
  top: Colors.green,
  ok: Colors.blue,
  dead: Colors.red,
};

export default function WarehousesScreen() {
  const { data = [], isLoading, refetch, isRefetching } = useQuery({
    queryKey: ["warehouses"],
    queryFn: () => api.get("/warehouses").then((r) => r.data),
  });

  return (
    <View style={s.container}>
      <View style={s.header}>
        <Text style={s.title}>Склады WB</Text>
        <Text style={s.subtitle}>Аналитика за 30 дней</Text>
      </View>

      <FlatList
        data={data}
        keyExtractor={(item: any) => item.warehouse_name}
        refreshControl={<RefreshControl refreshing={isRefetching} onRefresh={refetch} tintColor={Colors.primary} />}
        contentContainerStyle={s.list}
        renderItem={({ item, index }: { item: any; index: number }) => (
          <View style={s.card}>
            <View style={s.cardTop}>
              <Text style={s.rank}>#{index + 1}</Text>
              <Text style={s.name} numberOfLines={1}>{item.warehouse_name}</Text>
              <View style={[s.statusDot, { backgroundColor: STATUS_COLOR[item.status] }]} />
            </View>
            <View style={s.metrics}>
              <Metric label="Выручка" value={formatRub(item.revenue)} />
              <Metric label="Заказы" value={String(item.orders)} />
              <Metric label="Остаток" value={`${item.current_stock} шт`} />
              <Metric label="Оборач." value={item.turnover_rate.toFixed(2)} />
            </View>
            {item.status === "dead" && (
              <Text style={s.hint}>⚠ Низкие продажи при высоком остатке — рассмотрите перевоз</Text>
            )}
          </View>
        )}
      />
    </View>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <View style={{ flex: 1 }}>
      <Text style={{ fontSize: 11, color: Colors.textDim }}>{label}</Text>
      <Text style={{ fontSize: 13, color: Colors.text, fontWeight: "600" }}>{value}</Text>
    </View>
  );
}

const s = StyleSheet.create({
  container: { flex: 1, backgroundColor: Colors.bg },
  header: { paddingHorizontal: 20, paddingTop: 60, paddingBottom: 16 },
  title: { fontSize: 28, fontWeight: "bold", color: Colors.text },
  subtitle: { fontSize: 13, color: Colors.textMuted, marginTop: 4 },
  list: { padding: 16, gap: 10 },
  card: { backgroundColor: Colors.bgCard, borderRadius: 14, padding: 16, borderWidth: 1, borderColor: Colors.border },
  cardTop: { flexDirection: "row", alignItems: "center", marginBottom: 12, gap: 8 },
  rank: { fontSize: 14, color: Colors.textDim, width: 24 },
  name: { fontSize: 15, fontWeight: "600", color: Colors.text, flex: 1 },
  statusDot: { width: 10, height: 10, borderRadius: 5 },
  metrics: { flexDirection: "row", gap: 8 },
  hint: { fontSize: 12, color: Colors.yellow, marginTop: 8 },
});
