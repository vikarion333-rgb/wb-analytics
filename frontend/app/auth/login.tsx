import { useState } from "react";
import {
  View, Text, TextInput, TouchableOpacity,
  StyleSheet, Alert, ActivityIndicator,
} from "react-native";
import { useRouter } from "expo-router";
import { useAuthStore } from "@/stores/useAuthStore";
import { Colors } from "@/constants/colors";

export default function LoginScreen() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const { login } = useAuthStore();
  const router = useRouter();

  const handleLogin = async () => {
    if (!email || !password) return Alert.alert("Заполните все поля");
    setLoading(true);
    try {
      await login(email, password);
    } catch (e: any) {
      Alert.alert("Ошибка", e.response?.data?.detail ?? "Не удалось войти");
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={s.container}>
      <Text style={s.logo}>WB Analytics</Text>
      <Text style={s.subtitle}>Аналитика продаж Wildberries</Text>

      <TextInput
        style={s.input}
        placeholder="Email"
        placeholderTextColor={Colors.textDim}
        value={email}
        onChangeText={setEmail}
        keyboardType="email-address"
        autoCapitalize="none"
      />
      <TextInput
        style={s.input}
        placeholder="Пароль"
        placeholderTextColor={Colors.textDim}
        value={password}
        onChangeText={setPassword}
        secureTextEntry
      />

      <TouchableOpacity style={s.btn} onPress={handleLogin} disabled={loading}>
        {loading ? (
          <ActivityIndicator color="#fff" />
        ) : (
          <Text style={s.btnText}>Войти</Text>
        )}
      </TouchableOpacity>

      <TouchableOpacity onPress={() => router.push("/auth/register")}>
        <Text style={s.link}>Нет аккаунта? Зарегистрироваться</Text>
      </TouchableOpacity>
    </View>
  );
}

const s = StyleSheet.create({
  container: { flex: 1, backgroundColor: Colors.bg, padding: 24, justifyContent: "center" },
  logo: { fontSize: 32, fontWeight: "bold", color: Colors.text, textAlign: "center", marginBottom: 8 },
  subtitle: { fontSize: 14, color: Colors.textMuted, textAlign: "center", marginBottom: 48 },
  input: {
    backgroundColor: Colors.bgCard, color: Colors.text, borderRadius: 12,
    padding: 16, marginBottom: 12, fontSize: 16, borderWidth: 1, borderColor: Colors.border,
  },
  btn: { backgroundColor: Colors.primary, borderRadius: 12, padding: 16, alignItems: "center", marginTop: 8 },
  btnText: { color: "#fff", fontSize: 16, fontWeight: "600" },
  link: { color: Colors.primary, textAlign: "center", marginTop: 24, fontSize: 14 },
});
