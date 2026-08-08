const { INodeProperties } = require('n8n-workflow');

module.exports = {
  name: 'telethonApi',
  displayName: 'Telethon Bridge',
  documentationUrl: 'https://github.com/ashabulymn/Telethon-n8n',
  properties: [
    { displayName: 'Bridge URL', name: 'baseUrl', type: 'string', default: 'http://telethon-bridge:8080', required: true },
    { displayName: 'API Key', name: 'apiKey', type: 'string', typeOptions: { password: true }, default: '' }
  ]
};
