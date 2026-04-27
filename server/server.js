const AWS = require('aws-sdk');
const ses = new AWS.SES({ region: 'eu-west-3' });

const RECEIVER = 'contact@lallierfinance.com';
const SENDER = 'Lallier Finance <noreply@lallierfinance.com>';

const response = {
  statusCode: 200,
  headers: {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "https://lallierfinance.com",
    "Access-Control-Allow-Headers": "Content-Type"
  },
  isBase64Encoded: false,
  body: "{ \"result\": \"Success\"\n}"
}

exports.handler = async function (event) {
  console.log('Received event:', event);

  if (!event.body) {
    return response;
  }

  try {
    const data = JSON.parse(event.body);
    await sendEmail(data);
  } catch (error) {
    console.error(error);
  }

  return response;
};

async function sendEmail(data) {
  const params = {
    Destination: {
      ToAddresses: [
        RECEIVER
      ]
    },
    Message: {
      Body: {
        Text: {
          Data: `Nom: ${data.fullname}
Code Postal: ${data.postalCode}
Email: ${data.email}
Telephone: ${data.phone}

${data.message}`,
          Charset: 'UTF-8'
        }
      },
      Subject: {
        Data: 'Formulaire contact client ' + data.fullname,
        Charset: 'UTF-8'
      }
    },
    Source: SENDER
  };

  return ses.sendEmail(params).promise();
}
