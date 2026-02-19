import { FlatList, View, Text, StyleSheet, TouchableOpacity, RefreshControl } from "react-native";
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "expo-router";
import { api } from "@/lib/api";
import { Colors } from "@/constants/colors";
import { formatRub, formatPct } from "@/lib/utils";

const PROFITABILITY_COLOR: Record<string, string> = {
  good: Colors.green,
  ok: Colors.yellow,
  bad: Colors.red,
  unknown: Colors.textDim,
};

export default function ProductsScreen() {
  const router = useRouter();
  const { data = [], isLoading, refetch, isRefetching } = useQuery({
    queryKey: ["products"],
    queryFn: () => api.get("/products").then((r) => r.data),
  });

  return (
    <View style={s.container}>
      <View style={s.header}>
        <Text style={s.title}>Товары</Text>
        <Text style={s.subtitle}>{data.length} товаров · 30 дней</Text>
      </View>

      <FlatList
        data={data}
        keyExtractor={(item) => String(item.nm_id)}
        refreshControl={<RefreshControl refreshing={isRefetching} onRefresh={refetch} tintColor={Colors.primary} />}
        contentContainerStyle={s.list}
        renderItem={({ item }) => (
          <TouchableOpacity
            style={s.card}
            onPress={() => router.push(`/product/${item.nm_id}`)}
          >
            <View style={s.cardTop}>
              <Text style={s.productName} numberOfLines={1}>
                {item.name ?? `nmId: ${item.nm_id}`}
              </Text>
              <View style={[s.dot, { backgroundColor: PROFITABILITY_COLOR[item.profitability] }]} />
            </View>
            <Text style={s.article}>{item.supplier_article ?? "—"}</Text>
            <View style={s.metricsRow}>
              <MetricCell label="Выручка" value={formatRub(item.revenue)} />
              <MetricCell label="Выплата" value={formatRub(item.for_pay)} />
              <MetricCell label="Маржа" value={item.margin_pct != null ? formatPct(item.margin_pct) : "—"} />
              <MetricCell label="Продажи" value={String(item.orders ?? "—")} />
            </View>
          </TouchableOpacity>
        )}
      />
    </View>
  );
}

function MetricCell({ label, value }: { label: string; value: string }) {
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
  cardTop: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: 4 },
  productName: { fontSize: 15, fontWeight: "600", color: Colors.text, flex: 1 },
  dot: { width: 10, height: 10, borderRadius: 5, marginLeft: 8 },
  article: { fontSize: 12, color: Colors.textMuted, marginBottom: 12 },
  metricsRow: { flexDirection: "row", gap: 8 },
});
