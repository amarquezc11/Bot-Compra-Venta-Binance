<template>
  <div class="min-h-screen bg-gray-900 text-gray-100 font-sans antialiased p-6">

    <header class="max-w-7xl mx-auto mb-8 pb-6 border-b border-gray-800 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
      <div>
        <h1 class="text-3xl font-extrabold text-white tracking-tight flex items-center gap-3">
          <span class="text-indigo-500">🤖</span> CryptoBot Dashboard
        </h1>
        <p class="text-gray-400 text-sm mt-1">Monitoreo en tiempo real con Inteligencia Artificial & Binance Testnet</p>
      </div>
      <div class="flex items-center gap-3">
        <span class="inline-flex items-center px-3 py-1.5 rounded-full text-xs font-semibold bg-green-500/10 text-green-400 border border-green-500/20">
          <span class="w-2 h-2 mr-2 bg-green-400 rounded-full animate-pulse"></span> Sistema en Vivo
        </span>
      </div>
    </header>

    <main class="max-w-7xl mx-auto space-y-8">

      <section class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div class="bg-gradient-to-br from-indigo-900 to-slate-800 p-6 rounded-2xl border border-indigo-700/30 shadow-xl flex flex-col justify-between">
          <div>
            <p class="text-xs font-bold text-indigo-300 uppercase tracking-wider">Balance Estimado Total</p>
            <h3 class="text-4xl font-mono font-black text-white mt-2">
              ${{ balanceGeneral.total_usdt ? balanceGeneral.total_usdt.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : '0.00' }}
            </h3>
            <p class="text-xs text-indigo-200/60 mt-1">USDT Equivalente (Testnet)</p>
          </div>
          <p class="text-[10px] text-indigo-300/50 font-mono mt-4">Último cambio: {{ formatearHora(balanceGeneral.actualizado) }}</p>
        </div>

        <div class="lg:col-span-2 bg-gray-800 p-6 rounded-2xl border border-gray-700 shadow-xl">
          <h3 class="text-sm font-bold text-gray-400 uppercase tracking-wider mb-4">Billetera Desglosada</h3>
          <div v-if="!balanceGeneral.activos || balanceGeneral.activos.length === 0" class="text-gray-500 text-sm py-4">
            Esperando datos de activos...
          </div>
          <div v-else class="grid grid-cols-2 sm:grid-cols-3 gap-4">
            <div v-for="activo in balanceGeneral.activos" :key="activo.asset" class="bg-gray-900/40 p-3 rounded-xl border border-gray-700/50">
              <p class="text-xs font-bold text-gray-400">{{ activo.asset }}</p>
              <p class="text-lg font-mono font-bold text-gray-200 mt-1">{{ activo.disponible.toFixed(4) }}</p>
              <p class="text-[11px] text-gray-500 font-mono">${{ activo.valor_usdt.toFixed(2) }} USDT</p>
            </div>
          </div>
        </div>
      </section>

      <section>
        <h2 class="text-xl font-bold text-white mb-6 flex items-center gap-2">
          <span>📊</span> Monedas en Seguimiento Activo
        </h2>

        <div v-if="Object.keys(monedas).length === 0" class="text-center py-12 bg-gray-800 rounded-2xl border border-gray-700">
          <div class="animate-spin inline-block w-8 h-8 border-4 border-indigo-500 border-t-transparent rounded-full mb-4"></div>
          <p class="text-gray-400 text-sm">Esperando que el bot de Python inicie su primer ciclo...</p>
        </div>

        <div v-else class="grid grid-cols-1 xl:grid-cols-3 gap-8">
          <div v-for="(info, symbol) in monedas" :key="symbol" class="bg-gray-800 rounded-2xl border border-gray-700 shadow-2xl flex flex-col justify-between overflow-hidden">

            <div class="p-6 space-y-6">
              <div class="flex justify-between items-start">
                <div>
                  <h3 class="text-2xl font-black text-white tracking-tight">{{ symbol }}</h3>
                  <span class="text-[10px] font-mono text-gray-400 block mt-0.5">Último análisis: {{ formatearHora(info.actualizado) }}</span>
                </div>
                <div class="text-right">
                  <p class="text-2xl font-mono font-bold text-emerald-400">${{ info.precio ? info.precio.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : '0.00' }}</p>
                  <div class="flex gap-2 justify-end text-[10px] text-gray-400 font-mono mt-1">
                    <span>RSI: {{ info.rsi ? info.rsi.toFixed(1) : '--' }}</span>
                  </div>
                </div>
              </div>

              <div class="grid grid-cols-2 gap-3">
                <div class="bg-gray-900/60 p-3 rounded-xl border border-gray-700/40 text-center">
                  <span class="text-[10px] text-gray-400 uppercase font-bold tracking-wider">RandomForest</span>
                  <p :class="['text-sm font-extrabold mt-1', info.rf === 1 ? 'text-green-400' : 'text-red-400']">
                    {{ info.rf === 1 ? '🟢 COMPRAR' : '🔴 VENDER' }}
                  </p>
                </div>
                <div class="bg-gray-900/60 p-3 rounded-xl border border-gray-700/40 text-center">
                  <span class="text-[10px] text-indigo-300 uppercase font-bold tracking-wider">Gemini 2.0 Flash</span>
                  <p :class="['text-sm font-extrabold mt-1', info.gemini === 1 ? 'text-green-400' : 'text-red-400']">
                    {{ info.gemini === 1 ? '🟢 COMPRAR' : '🔴 VENDER' }}
                  </p>
                </div>
              </div>

              <div :class="['p-2.5 rounded-xl text-center text-xs font-bold border', info.rf === info.gemini ? 'bg-green-500/10 text-green-400 border-green-500/20' : 'bg-amber-500/10 text-amber-400 border-amber-500/20']">
                {{ info.rf === info.gemini ? '✅ Gemini ratificó el modelo' : '🔄 Gemini corrigió el modelo' }}
              </div>

              <div class="space-y-2">
                <span class="text-xs font-bold text-gray-400 uppercase tracking-wider block">🧠 Tesis de Inversión (Gemini):</span>
                <div class="bg-gray-900 p-4 rounded-xl h-40 overflow-y-auto border border-gray-700 text-xs text-gray-300 font-sans leading-relaxed whitespace-pre-line">
                  {{ info.razonamiento || 'Esperando justificación...' }}
                </div>
              </div>

              <div class="space-y-2">
                <span class="text-xs font-bold text-gray-400 uppercase tracking-wider block">📋 Últimas Operaciones:</span>
                <div class="bg-gray-900 rounded-xl overflow-hidden border border-gray-700">
                  <table class="w-full text-[11px] text-left">
                    <thead class="bg-gray-900/80 text-gray-400 border-b border-gray-700 font-mono">
                      <tr>
                        <th class="p-2">Tipo</th>
                        <th class="p-2">Precio</th>
                        <th class="p-2 text-right">Cant.</th>
                      </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-800 font-mono">
                      <tr v-for="orden in info.ultimas_ordenes" :key="orden.orderId" class="hover:bg-gray-800/30">
                        <td :class="['p-2 font-bold', orden.side === 'BUY' ? 'text-green-400' : 'text-red-400']">
                          {{ orden.side === 'BUY' ? 'COMPRA' : 'VENTA' }}
                        </td>
                        <td class="p-2 text-gray-300">${{ orden.precio.toLocaleString('en-US', {maximumFractionDigits: 2}) }}</td>
                        <td class="p-2 text-right text-gray-400">{{ orden.cantidad }}</td>
                      </tr>
                      <tr v-if="!info.ultimas_ordenes || info.ultimas_ordenes.length === 0">
                        <td colspan="3" class="p-3 text-center text-gray-500 italic">No hay registros de órdenes aún</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>

            </div>

            <div class="bg-gray-900/40 px-6 py-4 border-t border-gray-700/50 flex justify-between items-center">
              <span class="text-xs text-gray-400 font-semibold">Decisión Ejecutada:</span>
              <span :class="['px-3 py-1 rounded-md text-xs font-black uppercase tracking-wider', info.gemini === 1 ? 'bg-green-500 text-gray-950 shadow-md shadow-green-500/20' : 'bg-red-500 text-white shadow-md shadow-red-500/20']">
                {{ info.gemini === 1 ? 'MARKET BUY' : 'MARKET SELL' }}
              </span>
            </div>

          </div>
        </div>
      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { db } from '../firebase';
import { collection, onSnapshot, doc } from 'firebase/firestore';

// Referencias reactivas para la UI
const monedas = ref({});
const balanceGeneral = ref({});

onMounted(() => {
  // 1. Escuchar los datos de las monedas (Precios, Señales e Historial de órdenes independientes)
  const monedasRef = collection(db, "monitoreo");
  onSnapshot(monedasRef, (snapshot) => {
    const datosActualizados = {};
    snapshot.forEach((doc) => {
      datosActualizados[doc.id] = doc.data();
    });
    monedas.value = datosActualizados;
  });

  // 2. Escuchar la cuenta global (Saldo total en USDT y desglose de activos)
  const balanceRef = doc(db, "cuenta", "balance_general");
  onSnapshot(balanceRef, (docSnap) => {
    if (docSnap.exists()) {
      balanceGeneral.value = docSnap.data();
    }
  });
});

// Helper para extraer la hora legible local
const formatearHora = (isoString) => {
  if (!isoString) return '--:--:--';
  const date = new Date(isoString);
  return date.toLocaleTimeString('es-PA', { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true });
};
</script>

<style scoped>
/* Estilización fina del scroll de las tesis de Gemini */
::-webkit-scrollbar {
  width: 5px;
}
::-webkit-scrollbar-track {
  background: #111827;
}
::-webkit-scrollbar-thumb {
  background: #374151;
  border-radius: 99px;
}
::-webkit-scrollbar-thumb:hover {
  background: #4b5563;
}
</style>
