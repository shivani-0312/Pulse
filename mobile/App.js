
import React, { useState, useEffect, useRef } from "react";
import {
  View, Text, TextInput, TouchableOpacity,
  StyleSheet, ScrollView
} from "react-native";

const API_URL = "http://127.0.0.1:8000/api";

export default function App() {
  const [phone, setPhone] = useState("+910000000001");
  const [otp, setOtp] = useState("");
  const [devOtp, setDevOtp] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [token, setToken] = useState("");
  const [balance, setBalance] = useState("0.00");
  const [amount, setAmount] = useState("5");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [call, setCall] = useState(null);
  const [elapsed, setElapsed] = useState(0);
  const [callActive, setCallActive] = useState(false);

  const callRef = useRef(null);
  const busyRef = useRef(false);

  const headers = (authToken = token) => ({
    "Content-Type": "application/json",
    Authorization: `Token ${authToken}`,
  });

  const requestOTP = async () => {
    try {
      setLoading(true);
      setMessage("");
      const response = await fetch(`${API_URL}/auth/otp/request`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone }),
      });
      const data = await response.json();
      // console.log("START CALL RESPONSE:", data);
      if (!response.ok) throw new Error(data.error || "OTP request failed");
      setDevOtp(data.dev_otp);
      setOtpSent(true);
      setMessage("OTP sent successfully.");
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  };

  const loadWallet = async (authToken = token) => {
    const response = await fetch(`${API_URL}/wallet`, {
      headers: headers(authToken),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Wallet loading failed");
    setBalance(data.balance);
  };

  const verifyOTP = async () => {
    try {
      setLoading(true);
      setMessage("");
      const response = await fetch(`${API_URL}/auth/otp/verify`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone, code: otp }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "OTP verification failed");
      setToken(data.token);
      await loadWallet(data.token);
      setMessage("Login successful!");
    } catch (error) {
    
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  };

  const topUp = async () => {
    try {
      setLoading(true);
      setMessage("");
      const response = await fetch(`${API_URL}/wallet/topups`, {
        method: "POST",
        headers: headers(),
        body: JSON.stringify({ amount }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Top-up failed");
      setBalance(data.balance);
      setMessage("Wallet topped up successfully!");
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  };

  const startCall = async () => {
    console.log("START CALL BUTTON CLICKED");
    setMessage("Starting call...");
    if (busyRef.current) return;
    busyRef.current = true;
    try {
      setLoading(true);
      setMessage("");
      const response = await fetch(`${API_URL}/calls`, {
        method: "POST",
        headers: headers(),
        body: JSON.stringify({ listener_id: 1 }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Could not start call");
      callRef.current = data.call_id;
      setCall(data);
      setElapsed(0);
      setBalance(data.balance);
      setCallActive(data.active);
      setMessage(data.active ? "Connected to Asha" : "Call ended");
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
      busyRef.current = false;
    }
  };

  const heartbeat = async () => {
    const callId = callRef.current;
    if (!callId || busyRef.current) return;
    busyRef.current = true;
    try {
      const response = await fetch(
        `${API_URL}/calls/${callId}/heartbeat`,
        { method: "POST", headers: headers() }
      );
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Call update failed");
      setElapsed(data.elapsed_seconds);
      setBalance(data.balance);
      if (!data.active) {
        setCallActive(data.is_active);
        setMessage(data.is_active ? "Connected to Asha" : "Call ended");
        callRef.current = null;
      }
    } catch (error) {
      setMessage(error.message);
      setCallActive(false);
      callRef.current = null;
    } finally {
      busyRef.current = false;
    }
  };

  const endCall = async () => {
    const callId = callRef.current;
    if (!callId) return;
    try {
      setLoading(true);
      const response = await fetch(
        `${API_URL}/calls/${callId}/end`,
        { method: "POST", headers: headers() }
      );
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Could not end call");
      setBalance(data.balance);
      setCallActive(false);
      callRef.current = null;
      setMessage("Call ended successfully.");
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!callActive) return;
    const timer = setInterval(heartbeat, 15000);
    return () => clearInterval(timer);
  }, [callActive, token]);

  if (!token) {
    return (
      <View style={styles.container}>
        <Text style={styles.title}>Pulse</Text>
        <Text style={styles.subtitle}>Connect through audio calls</Text>
        <Text style={styles.label}>Phone Number</Text>
        <TextInput style={styles.input} value={phone}
          onChangeText={setPhone} keyboardType="phone-pad"
          editable={!otpSent} />
        {otpSent && <>
          <Text style={styles.otp}>Development OTP: {devOtp}</Text>
          <Text style={styles.label}>Enter OTP</Text>
          <TextInput style={styles.input} value={otp}
            onChangeText={setOtp} keyboardType="number-pad"
            maxLength={6} placeholder="Enter 6-digit OTP" />
        </>}
        <TouchableOpacity style={styles.button}
          onPress={otpSent ? verifyOTP : requestOTP} disabled={loading}>
          <Text style={styles.buttonText}>
            {loading ? "Please wait..." : otpSent ? "Verify OTP" : "Continue"}
          </Text>
        </TouchableOpacity>
        <Text style={styles.message}>{message}</Text>
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.title}>Pulse</Text>

      <View style={styles.wallet}>
        <Text style={styles.walletLabel}>Available Balance</Text>
        <Text style={styles.balance}>₹{balance}</Text>
      </View>

      {!callActive && (
        <>
          <Text style={styles.label}>Top-up Amount (₹)</Text>
          <TextInput style={styles.input} value={amount}
            onChangeText={setAmount} keyboardType="decimal-pad" />
          <TouchableOpacity style={styles.button}
            onPress={topUp} disabled={loading}>
            <Text style={styles.buttonText}>Add Money</Text>
          </TouchableOpacity>

          <View style={styles.listener}>
            <Text style={styles.listenerName}>Asha</Text>
            <Text style={styles.subtitle}>Available listener</Text>
            <TouchableOpacity
              style={styles.button}
              onPress={() => setMessage("BUTTON IS WORKING!")}
              disabled={false}
            >
              <Text style={styles.buttonText}>Start Call</Text>
            </TouchableOpacity>
          </View>
        </>
      )}

      {callActive && (
        <View style={styles.listener}>
          <Text style={styles.listenerName}>Calling Asha</Text>
          <Text style={styles.subtitle}>Audio call (mock)</Text>
          <Text style={styles.elapsed}>
            Elapsed: {Math.floor(elapsed / 60)}:
            {String(elapsed % 60).padStart(2, "0")}
          </Text>
          <Text style={styles.label}>Billing updates every 15 seconds</Text>
          <TouchableOpacity style={styles.endButton}
            onPress={endCall} disabled={loading}>
            <Text style={styles.buttonText}>End Call</Text>
          </TouchableOpacity>
        </View>
      )}

      <Text style={styles.message}>{message}</Text>
      <Text style={styles.footer}>Logged in as {phone}</Text>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1, justifyContent: "center",
    padding: 25, backgroundColor: "#F5F7FF",
  },
  title: {
    fontSize: 40, fontWeight: "bold",
    color: "#5546D7", textAlign: "center", marginBottom: 10,
  },
  subtitle: {
    fontSize: 18, color: "#666",
    textAlign: "center", marginBottom: 25,
  },
  label: { fontSize: 16, fontWeight: "600", marginBottom: 10 },
  input: {
    backgroundColor: "white", padding: 15,
    borderRadius: 10, borderWidth: 1,
    borderColor: "#DDD", fontSize: 16, marginBottom: 20,
  },
  button: {
    backgroundColor: "#5546D7", padding: 16,
    borderRadius: 10, alignItems: "center", marginTop: 10,
  },
  buttonText: { color: "white", fontSize: 17, fontWeight: "bold" },
  otp: { color: "#5546D7", fontSize: 17, fontWeight: "bold", marginBottom: 15 },
  wallet: {
    backgroundColor: "#5546D7", padding: 25,
    borderRadius: 15, marginBottom: 25, alignItems: "center",
  },
  walletLabel: { color: "white", fontSize: 16 },
  balance: { color: "white", fontSize: 35, fontWeight: "bold", marginTop: 10 },
  listener: {
    backgroundColor: "white", padding: 20, borderRadius: 15,
    marginTop: 30, alignItems: "center",
  },
  listenerName: { fontSize: 26, fontWeight: "bold", marginBottom: 10 },
  elapsed: { fontSize: 32, fontWeight: "bold", margin: 20 },
  endButton: {
    backgroundColor: "#D93025", padding: 16,
    borderRadius: 10, alignItems: "center", marginTop: 15,
  },
  message: { textAlign: "center", marginTop: 20, color: "#333" },
  footer: { textAlign: "center", marginTop: 25, color: "#777" },
});
