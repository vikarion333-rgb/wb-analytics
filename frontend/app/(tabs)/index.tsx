import { ScrollView, View, Text, StyleSheet, TouchableOpacity, RefreshControl } from "react-native";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Colors } from "@/constants/colors";
import { KpiCard } from "@/components/cards/KpiCard";
import { SalesChart } from "@/components/charts/SalesChart";
import { formatRub } from "@/lib/utils";

export default function DashboardScreen() {
  const { data, isLoading, refetch, isRefetching } = useQuery({
    queryKey: ["dashboard"],
    queryFn: () => api.get("/dashboard").then((r) => r.data),
  });

  const kpi = data?.kpi;
  const chart = data?.chart ?? [];

  return (
    <ScrollView
      style={s.container}
      contentContainerStyle={s.content}
      refreshControl={<RefreshControl refreshing={isRefetching} onRefresh={refetch} tintColor={Colors.primary} />}
    >
      <Text style={s.title}>Дашборд</Text>
      <Text style={s.subtitle}>Последние 30 дней</Text>

      <View style={s.kpiGrid}>
        <KpiCard label="Выручка" value={formatRub(kpi?.revenue)} loading={isLoading} />
        <KpiCard label="Выплаты WB" value={formatRub(kpi?.for_pay)} loading={isLoading} />
        <KpiCard label="Заказы" value={kpi?.orders_count?.toLocaleString()} loading={isLoading} />
        <KpiCard
          label="Комиссия WB"
          value={kpi?.wb_commission_pct ? `${kpi.wb_commission_pct.toFixed(1)}%` : "—"}
          loading={isLoading}
          valueColor={Colors.yellow}
        />
      </View>

      <Text style={s.sectionTitle}>Продажи по дням</Text>
      <SalesChart data={chart} loading={isLoading} />
    </ScrollView>
  );
}

const s = StyleSheet.create({
  container: { flex: 1, backgroundColor: Colors.bg },
  content: { padding: 20, paddingTop: 60 },
  title: { fontSize: 28, fontWeight: "bold", color: Colors.text },
  subtitle: { fontSize: 14, color: Colors.textMuted, marginTop: 4, marginBottom: 24 },
  kpiGrid: { flexDirection: "row", flexWrap: "wrap", gap: 12, marginBottom: 24 },
  sectionTitle: { fontSize: 18, fontWeight: "600", color: Colors.text, marginBottom: 12 },
});
