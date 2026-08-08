const { NodeOperationError } = require('n8n-workflow');

module.exports = {
  description: 'Minimal Telethon new-message trigger',
  defaults: { name: 'Telethon Trigger', color: '#229ED9' },
  inputs: [],
  outputs: ['main'],
  credentials: [{ name: 'telethonApi', required: true }],
  polling: true,
  properties: [
    { displayName: 'Chat Filter', name: 'chat', type: 'string', default: '', description: 'Optional username/chat ID. Leave empty for all chats.' },
    { displayName: 'Limit', name: 'limit', type: 'number', default: 20 }
  ],
  async poll() {
    const cred = await this.getCredentials('telethonApi');
    const chat = this.getNodeParameter('chat');
    const limit = this.getNodeParameter('limit');
    const qs = new URLSearchParams({ limit: String(limit) });
    if (chat) qs.set('chat', chat);
    const headers = {};
    if (cred.apiKey) headers['X-API-Key'] = cred.apiKey;
    const res = await fetch(cred.baseUrl.replace(/\/$/, '') + '/updates?' + qs.toString(), { headers });
    const text = await res.text();
    let data; try { data = JSON.parse(text); } catch { throw new NodeOperationError(this.getNode(), text); }
    if (!res.ok) throw new NodeOperationError(this.getNode(), data.detail || data.error || text);
    return (data.messages || []).map(m => ({ json: m }));
  }
};
