import React, { useState, useEffect, useMemo } from 'react';
import './App.css';

const App = () => {
  const [buildings, setBuildings] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedBuilding, setSelectedBuilding] = useState(null);
  const [userLocation, setUserLocation] = useState(null);
  const [nearbyBuildings, setNearbyBuildings] = useState([]);

  const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

  // Fetch buildings
  const fetchBuildings = async (search = '', category = '') => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (search) params.append('search', search);
      if (category) params.append('category', category);
      
      const response = await fetch(`${backendUrl}/api/buildings?${params}`);
      const data = await response.json();
      setBuildings(data.buildings);
      setCategories(data.categories);
    } catch (error) {
      console.error('Error fetching buildings:', error);
    } finally {
      setLoading(false);
    }
  };

  // Get user location
  const getUserLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const location = {
            lat: position.coords.latitude,
            lng: position.coords.longitude
          };
          setUserLocation(location);
          fetchNearbyBuildings(location.lat, location.lng);
        },
        (error) => {
          console.error('Error getting location:', error);
          // Default to UNIZULU coordinates if location access denied
          const defaultLocation = { lat: -28.8495, lng: 31.8046 };
          setUserLocation(defaultLocation);
          fetchNearbyBuildings(defaultLocation.lat, defaultLocation.lng);
        }
      );
    }
  };

  // Fetch nearby buildings
  const fetchNearbyBuildings = async (lat, lng) => {
    try {
      const response = await fetch(`${backendUrl}/api/buildings/nearby?lat=${lat}&lng=${lng}&radius=2`);
      const data = await response.json();
      setNearbyBuildings(data.nearby_buildings);
    } catch (error) {
      console.error('Error fetching nearby buildings:', error);
    }
  };

  useEffect(() => {
    fetchBuildings();
    getUserLocation();
  }, []);

  useEffect(() => {
    const timeoutId = setTimeout(() => {
      fetchBuildings(searchQuery, selectedCategory);
    }, 300);
    return () => clearTimeout(timeoutId);
  }, [searchQuery, selectedCategory]);

  // Filter buildings based on search
  const filteredBuildings = useMemo(() => {
    return buildings.filter(building =>
      building.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      building.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
      building.facilities.some(facility => 
        facility.toLowerCase().includes(searchQuery.toLowerCase())
      )
    );
  }, [buildings, searchQuery]);

  const getCategoryIcon = (category) => {
    const icons = {
      academic: '🏛️',
      administration: '🏢',
      library: '📚',
      residence: '🏠',
      sports: '⚽',
      dining: '🍽️'
    };
    return icons[category] || '🏢';
  };

  const getCategoryColor = (category) => {
    const colors = {
      academic: 'bg-blue-100 text-blue-800',
      administration: 'bg-gray-100 text-gray-800',
      library: 'bg-green-100 text-green-800',
      residence: 'bg-purple-100 text-purple-800',
      sports: 'bg-orange-100 text-orange-800',
      dining: 'bg-red-100 text-red-800'
    };
    return colors[category] || 'bg-gray-100 text-gray-800';
  };

  const getDirections = (building) => {
    if (userLocation && building.coordinates) {
      const url = `https://www.google.com/maps/dir/${userLocation.lat},${userLocation.lng}/${building.coordinates.lat},${building.coordinates.lng}`;
      window.open(url, '_blank');
    } else {
      alert('Location access required for directions');
    }
  };

  const calculateDistance = (building) => {
    if (!userLocation || !building.coordinates) return null;
    
    const R = 6371; // Earth's radius in km
    const dLat = (building.coordinates.lat - userLocation.lat) * Math.PI / 180;
    const dLng = (building.coordinates.lng - userLocation.lng) * Math.PI / 180;
    const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
              Math.cos(userLocation.lat * Math.PI / 180) * Math.cos(building.coordinates.lat * Math.PI / 180) *
              Math.sin(dLng/2) * Math.sin(dLng/2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
    return (R * c * 1000).toFixed(0); // Distance in meters
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      {/* Header */}
      <header className="bg-white shadow-lg border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-r from-blue-600 to-indigo-600 p-2 rounded-xl">
                <span className="text-2xl">🧭</span>
              </div>
              <div>
                <h1 className="text-3xl font-bold text-gray-900">UniPath Finder</h1>
                <p className="text-gray-600">University of Zululand Navigation</p>
              </div>
            </div>
            <button
              onClick={getUserLocation}
              className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors flex items-center space-x-2"
            >
              <span>📍</span>
              <span>Update Location</span>
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Search and Filters */}
        <div className="mb-8">
          <div className="bg-white rounded-2xl shadow-lg p-6">
            <div className="flex flex-col md:flex-row gap-4">
              {/* Search Input */}
              <div className="flex-1">
                <div className="relative">
                  <input
                    type="text"
                    placeholder="Search buildings, facilities, or departments..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="w-full pl-12 pr-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent text-lg"
                  />
                  <span className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400 text-xl">
                    🔍
                  </span>
                </div>
              </div>

              {/* Category Filter */}
              <div className="md:w-64">
                <select
                  value={selectedCategory}
                  onChange={(e) => setSelectedCategory(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent text-lg"
                >
                  <option value="">All Categories</option>
                  {categories.map((category) => (
                    <option key={category} value={category}>
                      {getCategoryIcon(category)} {category.charAt(0).toUpperCase() + category.slice(1)}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* Nearby Buildings Section */}
        {nearbyBuildings.length > 0 && (
          <div className="mb-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">📍 Nearby Buildings</h2>
            <div className="flex overflow-x-auto space-x-4 pb-4">
              {nearbyBuildings.slice(0, 5).map(({ building, distance }) => (
                <div
                  key={building.id}
                  className="flex-shrink-0 w-80 bg-white rounded-xl shadow-md hover:shadow-lg transition-shadow cursor-pointer border"
                  onClick={() => setSelectedBuilding(building)}
                >
                  <img
                    src={building.image_url}
                    alt={building.name}
                    className="w-full h-32 object-cover rounded-t-xl"
                  />
                  <div className="p-4">
                    <div className="flex items-center justify-between mb-2">
                      <span className={`px-2 py-1 rounded-full text-xs font-semibold ${getCategoryColor(building.category)}`}>
                        {getCategoryIcon(building.category)} {building.category}
                      </span>
                      <span className="text-sm text-gray-600">{distance}m away</span>
                    </div>
                    <h3 className="font-semibold text-gray-900 truncate">{building.name}</h3>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Buildings Grid */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold text-gray-900">
              🏢 All Buildings {filteredBuildings.length > 0 && `(${filteredBuildings.length})`}
            </h2>
            {loading && (
              <div className="flex items-center text-blue-600">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600 mr-2"></div>
                Loading...
              </div>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredBuildings.map((building) => (
              <div
                key={building.id}
                className="bg-white rounded-xl shadow-md hover:shadow-xl transition-all duration-300 cursor-pointer transform hover:-translate-y-1"
                onClick={() => setSelectedBuilding(building)}
              >
                <div className="relative">
                  <img
                    src={building.image_url}
                    alt={building.name}
                    className="w-full h-48 object-cover rounded-t-xl"
                  />
                  <div className="absolute top-4 left-4">
                    <span className={`px-3 py-1 rounded-full text-sm font-semibold ${getCategoryColor(building.category)}`}>
                      {getCategoryIcon(building.category)} {building.category}
                    </span>
                  </div>
                  {userLocation && (
                    <div className="absolute top-4 right-4 bg-white/90 backdrop-blur-sm px-2 py-1 rounded-lg text-sm font-semibold">
                      📍 {calculateDistance(building)}m
                    </div>
                  )}
                </div>

                <div className="p-6">
                  <h3 className="text-xl font-bold text-gray-900 mb-2">{building.name}</h3>
                  <p className="text-gray-600 mb-4 line-clamp-2">{building.description}</p>
                  
                  <div className="space-y-2 mb-4">
                    <div className="flex items-center text-sm text-gray-600">
                      <span className="mr-2">🏢</span>
                      {building.floor_count} floors
                    </div>
                    <div className="flex items-center text-sm text-gray-600">
                      <span className="mr-2">🕒</span>
                      {building.operating_hours}
                    </div>
                    {building.accessibility && (
                      <div className="flex items-center text-sm text-green-600">
                        <span className="mr-2">♿</span>
                        Wheelchair accessible
                      </div>
                    )}
                  </div>

                  <div className="flex flex-wrap gap-2 mb-4">
                    {building.facilities.slice(0, 3).map((facility, index) => (
                      <span
                        key={index}
                        className="px-2 py-1 bg-gray-100 text-gray-700 rounded-full text-xs"
                      >
                        {facility}
                      </span>
                    ))}
                    {building.facilities.length > 3 && (
                      <span className="px-2 py-1 bg-gray-100 text-gray-700 rounded-full text-xs">
                        +{building.facilities.length - 3} more
                      </span>
                    )}
                  </div>

                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      getDirections(building);
                    }}
                    className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 rounded-lg transition-colors font-semibold"
                  >
                    🧭 Get Directions
                  </button>
                </div>
              </div>
            ))}
          </div>

          {filteredBuildings.length === 0 && !loading && (
            <div className="text-center py-12">
              <div className="text-6xl mb-4">🔍</div>
              <h3 className="text-xl font-semibold text-gray-700 mb-2">No buildings found</h3>
              <p className="text-gray-500">Try adjusting your search or filter criteria</p>
            </div>
          )}
        </div>
      </div>

      {/* Building Detail Modal */}
      {selectedBuilding && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="relative">
              <img
                src={selectedBuilding.image_url}
                alt={selectedBuilding.name}
                className="w-full h-64 object-cover rounded-t-2xl"
              />
              <button
                onClick={() => setSelectedBuilding(null)}
                className="absolute top-4 right-4 bg-white/90 backdrop-blur-sm hover:bg-white text-gray-800 rounded-full p-2 transition-colors"
              >
                ✕
              </button>
              <div className="absolute bottom-4 left-4">
                <span className={`px-3 py-1 rounded-full text-sm font-semibold ${getCategoryColor(selectedBuilding.category)}`}>
                  {getCategoryIcon(selectedBuilding.category)} {selectedBuilding.category}
                </span>
              </div>
            </div>

            <div className="p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">{selectedBuilding.name}</h2>
              <p className="text-gray-600 mb-6">{selectedBuilding.description}</p>

              <div className="grid grid-cols-2 gap-4 mb-6">
                <div className="flex items-center text-gray-600">
                  <span className="mr-3 text-xl">🏢</span>
                  <div>
                    <div className="font-semibold">Floors</div>
                    <div>{selectedBuilding.floor_count}</div>
                  </div>
                </div>
                <div className="flex items-center text-gray-600">
                  <span className="mr-3 text-xl">🕒</span>
                  <div>
                    <div className="font-semibold">Hours</div>
                    <div>{selectedBuilding.operating_hours}</div>
                  </div>
                </div>
                {selectedBuilding.contact_info && (
                  <div className="flex items-center text-gray-600 col-span-2">
                    <span className="mr-3 text-xl">📧</span>
                    <div>
                      <div className="font-semibold">Contact</div>
                      <div>{selectedBuilding.contact_info}</div>
                    </div>
                  </div>
                )}
              </div>

              <div className="mb-6">
                <h3 className="font-bold text-gray-900 mb-3">🛠️ Facilities & Services</h3>
                <div className="flex flex-wrap gap-2">
                  {selectedBuilding.facilities.map((facility, index) => (
                    <span
                      key={index}
                      className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium"
                    >
                      {facility}
                    </span>
                  ))}
                </div>
              </div>

              <div className="flex gap-3">
                <button
                  onClick={() => getDirections(selectedBuilding)}
                  className="flex-1 bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg transition-colors font-semibold"
                >
                  🧭 Get Directions
                </button>
                <button
                  onClick={() => setSelectedBuilding(null)}
                  className="px-6 bg-gray-200 hover:bg-gray-300 text-gray-800 py-3 rounded-lg transition-colors font-semibold"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Future Chatbot Placeholder */}
      <div className="fixed bottom-6 right-6">
        <div className="bg-white rounded-full shadow-lg p-4 border border-gray-200">
          <div className="text-2xl">💬</div>
          <div className="absolute -top-2 -right-2 bg-yellow-400 text-yellow-800 text-xs px-2 py-1 rounded-full font-bold">
            Soon
          </div>
        </div>
      </div>
    </div>
  );
};

export default App;