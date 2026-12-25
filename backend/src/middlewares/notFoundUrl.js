import AppError from "../utils/AppError.js";

const notFoundUrl = (req, res, next) => {
    next(
        new AppError(`Route not found ${req.originalUrl}`, 404)
    );
}

export default notFoundUrl;