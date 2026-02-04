/**
 * Product Card Component
 * Displays scanned item details
 */
import React from 'react';
import { ItemResponse } from '../api/itemApi';

interface ProductCardProps {
  item: ItemResponse;
}

const ProductCard: React.FC<ProductCardProps> = ({ item }) => {
  return (
    <div className="bg-white border border-gray-200 rounded-xl p-4 sm:p-6 shadow-sm">
      <div className="flex flex-col sm:flex-row gap-4 sm:gap-6">
        {/* Product Image */}
        <div className="w-full sm:w-32 h-40 sm:h-32 bg-gray-100 rounded-lg flex items-center justify-center overflow-hidden flex-shrink-0">
          {item.image_url ? (
            <img
              src={item.image_url}
              alt={item.name}
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="text-gray-400">
              <svg className="w-12 sm:w-16 h-12 sm:h-16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
            </div>
          )}
        </div>

        {/* Product Details */}
        <div className="flex-1">
          <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2 mb-2">
            <div>
              <h3 className="text-lg sm:text-xl font-bold text-gray-900">{item.name}</h3>
              {item.category && (
                <p className="text-xs sm:text-sm text-gray-500">{item.category}</p>
              )}
            </div>
            <div className="flex items-center sm:flex-col sm:items-end gap-2 sm:gap-0 sm:text-right">
              <p className="text-xl sm:text-2xl font-bold text-green-600">₹{item.price}</p>
              <span className={`inline-block px-2 sm:px-3 py-1 text-xs font-semibold rounded-full ${item.status === 'AVAILABLE'
                  ? 'bg-green-100 text-green-800'
                  : 'bg-red-100 text-red-800'
                }`}>
                {item.status}
              </span>
            </div>
          </div>

          {/* Additional Info */}
          <div className="space-y-2 mt-4">
            {item.size && (
              <div className="flex items-center gap-2 text-sm">
                <span className="text-gray-500">Size:</span>
                <span className="font-medium">{item.size}</span>
              </div>
            )}
            {item.description && (
              <p className="text-sm text-gray-600">{item.description}</p>
            )}
            {item.barcode && (
              <div className="flex items-center gap-2 text-xs text-gray-400">
                <span>Barcode:</span>
                <span className="font-mono">{item.barcode}</span>
              </div>
            )}
            <div className="flex items-center gap-2 text-xs text-gray-400">
              <span>Item ID:</span>
              <span className="font-mono">{item.item_uuid.substring(0, 16)}...</span>
            </div>
          </div>

          {/* Success Indicator */}
          <div className="mt-4 flex items-center gap-2 text-green-600">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
            <span className="text-sm font-medium">Successfully scanned</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductCard;