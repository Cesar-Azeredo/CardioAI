import { useState } from 'react';
import {
  ActivityIndicator, Image, Platform, Pressable, ScrollView,
  StyleSheet, Text, TextInput, View,
} from 'react-native';
import { StatusBar } from 'expo-status-bar';
import * as ImagePicker from 'expo-image-picker';
import { File } from 'expo-file-system';

// Endereço do backend Flask. No celular, use o IP do computador na mesma rede Wi-Fi
// (ex.: http://192.168.0.15:5000). Também pode ser definido em .env: EXPO_PUBLIC_API_URL=...
const API_PADRAO = process.env.EXPO_PUBLIC_API_URL || 'http://192.168.0.10:5000';

const CORES = { fundo: '#f5f6f8', azul: '#1b2a41', vermelho: '#c0392b', verde: '#1e8449', suave: '#6b7280', borda: '#e3e6ea' };

export default function App() {
  const [api, setApi] = useState(API_PADRAO);
  const [imagem, setImagem] = useState(null);
  const [resultado, setResultado] = useState(null);
  const [carregando, setCarregando] = useState(false);
  const [erro, setErro] = useState(null);

  async function escolher(origem) {
    setErro(null);
    setResultado(null);
    const permissao = origem === 'camera'
      ? await ImagePicker.requestCameraPermissionsAsync()
      : await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permissao.granted) {
      setErro('Permissão negada. Libere o acesso nas configurações do aparelho.');
      return;
    }
    const opcoes = { mediaTypes: ['images'], quality: 1, allowsEditing: false };
    const res = origem === 'camera'
      ? await ImagePicker.launchCameraAsync(opcoes)
      : await ImagePicker.launchImageLibraryAsync(opcoes);
    if (!res.canceled) setImagem(res.assets[0]);
  }

  async function analisar() {
    if (!imagem) return;
    setCarregando(true);
    setErro(null);
    setResultado(null);
    try {
      const form = new FormData();
      const nome = imagem.fileName || 'radiografia.jpg';
      if (Platform.OS === 'web') {
        const blob = await (await fetch(imagem.uri)).blob();
        form.append('imagem', blob, nome);
      } else {
        // O fetch do Expo (SDK 52+) não aceita mais o formato { uri, name, type } do React Native.
        // O File do expo-file-system implementa a interface de Blob e é enviado como arquivo,
        // com o nome (e a extensão) do arquivo local escolhido.
        form.append('imagem', new File(imagem.uri), nome);
      }
      const resposta = await fetch(`${api.replace(/\/$/, '')}/api/predict`, { method: 'POST', body: form });
      const json = await resposta.json();
      if (!resposta.ok) throw new Error(json.erro || `Erro ${resposta.status}`);
      setResultado(json);
    } catch (e) {
      setErro(`Não foi possível analisar: ${e.message}. Confira o endereço do servidor e se o Flask está rodando.`);
    } finally {
      setCarregando(false);
    }
  }

  const positivo = resultado?.sugere_cardiomegalia;
  const corResultado = positivo ? CORES.vermelho : CORES.verde;

  return (
    <View style={estilos.tela}>
      <StatusBar style="light" />
      <View style={estilos.topo}>
        <Text style={estilos.marca}><Text style={{ color: '#ff6b6b' }}>♥</Text> CardioIA</Text>
        <Text style={estilos.sub}>Triagem de cardiomegalia em raio-X de tórax</Text>
      </View>

      <ScrollView contentContainerStyle={estilos.conteudo}>
        <View style={estilos.cartao}>
          <Text style={estilos.rotulo}>Servidor (Flask)</Text>
          <TextInput style={estilos.campo} value={api} onChangeText={setApi} autoCapitalize="none" autoCorrect={false} keyboardType="url" />
        </View>

        <View style={estilos.cartao}>
          <Text style={estilos.titulo}>1. Escolha a radiografia</Text>
          <View style={estilos.linha}>
            <Pressable style={[estilos.botao, estilos.botaoSecundario]} onPress={() => escolher('galeria')}>
              <Text style={estilos.textoSecundario}>Galeria</Text>
            </Pressable>
            <Pressable style={[estilos.botao, estilos.botaoSecundario]} onPress={() => escolher('camera')}>
              <Text style={estilos.textoSecundario}>Câmera</Text>
            </Pressable>
          </View>
          {imagem && <Image source={{ uri: imagem.uri }} style={estilos.previa} resizeMode="contain" />}
          <Pressable
            style={[estilos.botao, { backgroundColor: CORES.vermelho, opacity: imagem && !carregando ? 1 : 0.5 }]}
            onPress={analisar}
            disabled={!imagem || carregando}
          >
            {carregando ? <ActivityIndicator color="#fff" /> : <Text style={estilos.textoBotao}>Analisar imagem</Text>}
          </Pressable>
          {erro && <Text style={estilos.erro}>{erro}</Text>}
        </View>

        {resultado && (
          <View style={[estilos.cartao, { borderLeftWidth: 6, borderLeftColor: corResultado }]}>
            <Text style={estilos.titulo}>2. Resultado</Text>
            <Text style={[estilos.classe, { color: corResultado }]}>{resultado.classe}</Text>
            <Text>Probabilidade de cardiomegalia: <Text style={{ fontWeight: '700' }}>{(resultado.probabilidade * 100).toFixed(1)}%</Text></Text>
            <View style={estilos.barra}>
              <View style={[estilos.preenchimento, { width: `${resultado.probabilidade * 100}%`, backgroundColor: corResultado }]} />
              <View style={[estilos.marcador, { left: `${resultado.limiar * 100}%` }]} />
            </View>
            <Text style={estilos.legenda}>Traço preto = limiar de decisão ({(resultado.limiar * 100).toFixed(0)}%)</Text>
            <Text style={estilos.mensagem}>{resultado.mensagem}</Text>
            <Text style={estilos.rotulo}>Grad-CAM — regiões que mais pesaram na decisão</Text>
            <Image source={{ uri: `data:image/png;base64,${resultado.gradcam_png}` }} style={estilos.previa} resizeMode="contain" />
            <Text style={estilos.legenda}>{resultado.modelo} · {resultado.tempo_ms} ms</Text>
            <Text style={estilos.aviso}>⚠️ {resultado.aviso}</Text>
          </View>
        )}
        <Text style={estilos.rodape}>Grupo Zion · FIAP · Fase 4 · protótipo acadêmico</Text>
      </ScrollView>
    </View>
  );
}

const estilos = StyleSheet.create({
  tela: { flex: 1, backgroundColor: CORES.fundo },
  topo: { backgroundColor: CORES.azul, paddingTop: 48, paddingBottom: 16, alignItems: 'center' },
  marca: { color: '#fff', fontSize: 26, fontWeight: '700' },
  sub: { color: '#dfe6ee', fontSize: 13 },
  conteudo: { padding: 16, gap: 14 },
  cartao: { backgroundColor: '#fff', borderRadius: 12, borderWidth: 1, borderColor: CORES.borda, padding: 16, gap: 10 },
  titulo: { fontSize: 17, fontWeight: '700' },
  rotulo: { fontSize: 13, color: CORES.suave },
  campo: { borderWidth: 1, borderColor: CORES.borda, borderRadius: 8, padding: 10, fontSize: 14 },
  linha: { flexDirection: 'row', gap: 10 },
  botao: { flex: 1, padding: 14, borderRadius: 8, alignItems: 'center' },
  botaoSecundario: { borderWidth: 1, borderColor: CORES.azul },
  textoSecundario: { color: CORES.azul, fontWeight: '600' },
  textoBotao: { color: '#fff', fontWeight: '700', fontSize: 16 },
  previa: { width: '100%', height: 260, borderRadius: 8, backgroundColor: '#000' },
  erro: { color: CORES.vermelho, fontWeight: '600' },
  classe: { fontSize: 24, fontWeight: '700' },
  barra: { height: 14, backgroundColor: '#eceff3', borderRadius: 7, marginTop: 4 },
  preenchimento: { height: 14, borderRadius: 7 },
  marcador: { position: 'absolute', top: -4, width: 2, height: 22, backgroundColor: '#1f2933' },
  legenda: { fontSize: 12, color: CORES.suave },
  mensagem: { fontSize: 15 },
  aviso: { backgroundColor: '#fff8e1', borderWidth: 1, borderColor: '#f6d365', borderRadius: 8, padding: 10, fontSize: 13 },
  rodape: { textAlign: 'center', color: CORES.suave, fontSize: 12, marginVertical: 12 },
});
