import { View, Text, StyleSheet, Dimensions } from "react-native";
import { Colors } from "@/constants/colors";

const { width } = Dimensions.get("window");

interface SalesChartProps {
  data: Array<{ day: string; revenue: number; orders: number }>;
  loading?: boolean;
}

export function SalesChart({ data, loading }: SalesChartProps) {
  if (loading) {
    return <View style={[s.container, s.skeleton]} />;
  }

  if (!data.length) {
    return (
      <View style={[s.container, s.empty]}>
        <Text style={s.emptyText}>Нет данных за период</Text>
      </View>
    );
  }

  const maxRevenue = Math.max(...data.map((d) => d.revenue), 1);
  const chartHeight = 140;

  return (
    <View style={s.container}>
      <View style={s.bars}>
        {data.slice(-14).map((item, i) => {
          const barHeight = (item.revenue / maxRevenue) * chartHeight;
          return (
            <View key={item.day} style={s.barWrapper}>
              <View style={[s.bar, { height: Math.max(barHeight, 4) }]} />
            </View>
          );
        })}
      </View>
      <View style={s.footer}>
        <Text style={s.footerText}>{data[0]?.day?.slice(5)}</Text>
        <Text style={s.footerText}>{data[data.length - 1]?.day?.slice(5)}</Text>
      </View>
    </View>
  );
}

const s = StyleSheet.create({
  container: {
    backgroundColor: Colors.bgCard,
    borderRadius: 14,
    padding: 16,
    borderWidth: 1,
    borderColor: Colors.border,
    minHeight: 180,
  },
  skeleton: { backgroundColor: Colors.bgCard },
  empty: { justifyContent: "center", alignItems: "center" },
  emptyText: { color: Colors.textDim, fontSize: 14 },
  bars: { flexDirection: "row", alignItems: "flex-end", height: 140, gap: 3 },
  barWrapper: { flex: 1, alignItems: "center", justifyContent: "flex-end", height: 140 },
  bar: { width: "100%", backgroundColor: Colors.primary, borderRadius: 3, minHeight: 4 },
  footer: { flexDirection: "row", justifyContent: "space-between", marginTop: 8 },
  footerText: { fontSize: 11, color: Colors.textDim },
});
