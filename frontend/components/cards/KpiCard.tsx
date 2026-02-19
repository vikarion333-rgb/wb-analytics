import { View, Text, StyleSheet } from "react-native";
import { Colors } from "@/constants/colors";

interface KpiCardProps {
  label: string;
  value?: string;
  loading?: boolean;
  valueColor?: string;
}

export function KpiCard({ label, value, loading, valueColor }: KpiCardProps) {
  return (
    <View style={s.card}>
      <Text style={s.label}>{label}</Text>
      {loading ? (
        <View style={s.skeleton} />
      ) : (
        <Text style={[s.value, valueColor ? { color: valueColor } : {}]}>
          {value ?? "—"}
        </Text>
      )}
    </View>
  );
}

const s = StyleSheet.create({
  card: {
    backgroundColor: Colors.bgCard,
    borderRadius: 14,
    padding: 16,
    flex: 1,
    minWidth: "45%",
    borderWidth: 1,
    borderColor: Colors.border,
  },
  label: { fontSize: 12, color: Colors.textMuted, marginBottom: 8 },
  value: { fontSize: 20, fontWeight: "700", color: Colors.text },
  skeleton: { height: 24, backgroundColor: Colors.bgInput, borderRadius: 6 },
});
