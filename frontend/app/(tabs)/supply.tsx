import { FlatList, View, Text, StyleSheet, TouchableOpacity, RefreshControl } from "react-native";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Colors } from "@/constants/colors";

const STATUS_COLOR: Record<string, string> = {
  critical: Colors.red,
  urgent: Colors.yellow,
  soon: Colors.blue,
  ok: Colors.green,
};

const STATUS_LABEL: Record<string, string> = {
  critical: "КРИТИЧНО",
  urgent: "СРОЧНО",
  soon: "СКОРО",
  ok: "OK",
};

export default function SupplyScreen() {
  const { data = [], isLoading, refetch, isRefetching } = useQuery({
    queryKey: ["supply-plan"],
    queryFn: () => api.get("/supply-plan").then((r) => r.data),
  });

  const urgent = data.filter((i: any) => i.need_order_now);
  const ok = data.filter((i: any) => !i.need_order_now);

  return (
    <View style={s.container}>
      <View style={s.header}>
        <Text style={s.title}>План поставок</Text>
        {urgent.length > 0 && (
          <View style={s.alertBadge}>
            <Text style={s.alertText}>{urgent.length} товаров требуют заказа</Text>
          </View>
        )}
      </View>

      <FlatList
        data={data}
        keyExtractor={(item) => String(item.nm_id)}
        refreshControl={<RefreshControl refreshing={isRefetching} onRefresh={refetch} tintColor={Colors.primary} />}
        contentContainerStyle={s.list}
        renderItem={({ item }) => (
          <View style={[s.card, item.need_order_now && s.cardUrgent]}>
            <View style={s.cardTop}>
              <Text style={s.name} numberOfLines={1}>{item.name ?? `nmId: ${item.nm_id}`}</Text>
              <View style={[s.badge, { backgroundColor: STATUS_COLOR[item.status] + "30" }]}>
                <Text style={[s.badgeText, { color: STATUS_COLOR[item.status] }]}>
                  {STATUS_LABEL[item.status]}
                </Text>
              </View>
            </View>
            <Text style={s.article}>{item.supplier_article ?? "—"}</Text>
            <View style={s.metrics}>
              <Metric label="Остаток" value={`${item.current_stock} шт`} />
              <Metric label="Продаж/день" value={`${item.avg_daily_sales}`} />
              <Metric label="Дней осталось" value={item.days_of_stock != null ? `${item.days_of_stock}` : "—"} />
              <Metric label="Заказать" value={`${item.qty_to_order} шт`} highlight />
            </View>
            {item.order_deadline && (
              <Text style={s.deadline}>⚠ Заказать до: {item.order_deadline}</Text>
            )}
          </View>
        )}
      />
    </View>
  );
}

function Metric({ label, value, highlight }: { label: string; value: string; highlight?: boolean }) {
  return (
    <View style={{ flex: 1 }}>
      <Text style={{ fontSize: 11, color: Colors.textDim }}>{label}</Text>
      <Text style={{ fontSize: 13, color: highlight ? Colors.primary : Colors.text, fontWeight: highlight ? "700" : "600" }}>
        {value}
      </Text>
    </View>
  );
}

const s = StyleSheet.create({
  container: { flex: 1, backgroundColor: Colors.bg },
  header: { paddingHorizontal: 20, paddingTop: 60, paddingBottom: 16 },
  title: { fontSize: 28, fontWeight: "bold", color: Colors.text },
  alertBadge: { backgroundColor: Colors.red + "20", borderRadius: 8, paddingHorizontal: 12, paddingVertical: 6, marginTop: 8, alignSelf: "flex-start" },
  alertText: { color: Colors.red, fontSize: 13, fontWeight: "600" },
  list: { padding: 16, gap: 10 },
  card: { backgroundColor: Colors.bgCard, borderRadius: 14, padding: 16, borderWidth: 1, borderColor: Colors.border },
  cardUrgent: { borderColor: Colors.yellow },
  cardTop: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: 4 },
  name: { fontSize: 15, fontWeight: "600", color: Colors.text, flex: 1 },
  article: { fontSize: 12, color: Colors.textMuted, marginBottom: 10 },
  badge: { paddingHorizontal: 8, paddingVertical: 3, borderRadius: 6, marginLeft: 8 },
  badgeText: { fontSize: 11, fontWeight: "700" },
  metrics: { flexDirection: "row", gap: 8, marginBottom: 8 },
  deadline: { fontSize: 12, color: Colors.yellow, marginTop: 4 },
});
