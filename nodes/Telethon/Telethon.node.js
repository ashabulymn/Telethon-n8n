const { NodeOperationError } = require('n8n-workflow');

async function callApi(baseUrl, apiKey, path, method, body) {
  const url = baseUrl.replace(/\/$/, '') + path;
  const headers = { 'Content-Type': 'application/json' };
  if (apiKey) headers['X-API-Key'] = apiKey;
  const res = await fetch(url, { method, headers, body: body ? JSON.stringify(body) : undefined });
  const text = await res.text();
  let data; try { data = JSON.parse(text); } catch { data = { raw: text }; }
  if (!res.ok) throw new Error(data.detail || data.error || text || `HTTP ${res.status}`);
  return data;
}

module.exports = {
  description: 'Minimal Telethon MTProto operations',
  defaults: { name: 'Telethon', color: '#229ED9' },
  inputs: ['main'],
  outputs: ['main'],
  credentials: [{ name: 'telethonApi', required: true }],
  properties: [
    { displayName: 'Operation', name: 'operation', type: 'options', options: [
      { name: 'Send Message', value: 'sendMessage' },
      { name: 'Forward Message', value: 'forwardMessage' }
    ], default: 'sendMessage' },
    { displayName: 'Chat', name: 'chat', type: 'string', default: '', required: true, description: 'Username, chat ID, or Telegram entity.' },
    { displayName: 'Message', name: 'message', type: 'string', typeOptions: { rows: 4 }, default: '', displayOptions: { show: { operation: ['sendMessage'] } } },
    { displayName: 'Source Chat', name: 'sourceChat', type: 'string', default: '', displayOptions: { show: { operation: ['forwardMessage'] } }, required: true },
    { displayName: 'Message ID', name: 'messageId', type: 'number', default: 0, displayOptions: { show: { operation: ['forwardMessage'] } }, required: true }
  ],
  async execute() {
    const items = this.getInputData();
    const cred = await this.getCredentials('telethonApi');
    const out = [];
    for (let i=0;i<items.length;i++) {
      try {
        let result;
        if (this.getNodeParameter('operation', i) === 'sendMessage') {
          result = await callApi(cred.baseUrl, cred.apiKey, '/send', 'POST', {
            chat: this.getNodeParameter('chat', i),
            message: this.getNodeParameter('message', i)
          });
        } else {
          result = await callApi(cred.baseUrl, cred.apiKey, '/forward', 'POST', {
            source_chat: this.getNodeParameter('sourceChat', i),
            message_id: this.getNodeParameter('messageId', i),
            target_chat: this.getNodeParameter('chat', i)
          });
        }
        out.push({ json: result });
      } catch (e) {
        throw new NodeOperationError(this.getNode(), `Telethon failed: ${e.message}`, { itemIndex: i });
      }
    }
    return [out];
  }
};
