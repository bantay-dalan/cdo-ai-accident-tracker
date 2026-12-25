import express from 'express';
import dotenv from 'dotenv';
import cors from 'cors';
import notFoundUrl from './src/middlewares/notFoundUrl.js';

dotenv.config();

const app = express();

app.use(express.json());
app.use(cors());

const PORT = process.env.PORT || 5000;

app.use(notFoundUrl);

app.listen(PORT, () => {
    console.log(`Server running at port ${PORT}`);
});
