import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  Image,
  TouchableOpacity,
  ScrollView,
  Alert,
  ActivityIndicator,
  Linking,
  StyleSheet,
} from 'react-native';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import axios from 'axios';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface Contact {
  id: string;
  name: string;
  phone: string;
  photoBase64: string;
  createdAt: string;
}

export default function ContactDetailScreen() {
  const router = useRouter();
  const { id } = useLocalSearchParams();
  const [contact, setContact] = useState<Contact | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchContact();
  }, [id]);

  const fetchContact = async () => {
    try {
      const response = await axios.get(`${EXPO_PUBLIC_BACKEND_URL}/api/contacts/${id}`);
      setContact(response.data);
    } catch (error) {
      console.error('Error fetching contact:', error);
      Alert.alert('Error', 'Failed to fetch contact details');
    } finally {
      setLoading(false);
    }
  };

  const handleCall = () => {
    if (contact) {
      Alert.alert(
        'Call Contact',
        `Call ${contact.name} at ${contact.phone}?`,
        [
          { text: 'Cancel', style: 'cancel' },
          {
            text: 'Call',
            onPress: () => {
              const phoneNumber = `tel:${contact.phone}`;
              Linking.canOpenURL(phoneNumber)
                .then((supported) => {
                  if (supported) {
                    Linking.openURL(phoneNumber);
                  } else {
                    Alert.alert('Error', 'Phone calling is not supported on this device');
                  }
                })
                .catch((err) => {
                  Alert.alert('Error', 'Failed to make call');
                  console.error(err);
                });
            },
          },
        ]
      );
    }
  };

  const handleDelete = () => {
    Alert.alert(
      'Delete Contact',
      `Are you sure you want to delete ${contact?.name}?`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete',
          style: 'destructive',
          onPress: async () => {
            try {
              await axios.delete(`${EXPO_PUBLIC_BACKEND_URL}/api/contacts/${id}`);
              Alert.alert('Success', 'Contact deleted successfully', [
                { text: 'OK', onPress: () => router.back() },
              ]);
            } catch (error) {
              console.error('Error deleting contact:', error);
              Alert.alert('Error', 'Failed to delete contact');
            }
          },
        },
      ]
    );
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#3b82f6" />
      </View>
    );
  }

  if (!contact) {
    return (
      <View style={styles.centerContainer}>
        <Text style={styles.notFoundText}>Contact not found</Text>
      </View>
    );
  }

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        {contact.photoBase64 ? (
          <Image source={{ uri: contact.photoBase64 }} style={styles.photo} />
        ) : (
          <View style={styles.placeholderPhoto}>
            <Ionicons name="person" size={96} color="#3b82f6" />
          </View>
        )}
        <Text style={styles.name}>{contact.name}</Text>
        <Text style={styles.phone}>{contact.phone}</Text>
      </View>

      <View style={styles.actions}>
        <TouchableOpacity
          onPress={handleCall}
          style={styles.callButton}
          activeOpacity={0.8}
        >
          <Ionicons name="call" size={24} color="white" />
          <Text style={styles.callButtonText}>Call</Text>
        </TouchableOpacity>

        <TouchableOpacity
          onPress={handleDelete}
          style={styles.deleteButton}
          activeOpacity={0.8}
        >
          <Ionicons name="trash" size={24} color="white" />
          <Text style={styles.deleteButtonText}>Delete Contact</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  centerContainer: {
    flex: 1,
    backgroundColor: '#f9fafb',
    alignItems: 'center',
    justifyContent: 'center',
  },
  header: {
    alignItems: 'center',
    paddingVertical: 32,
  },
  photo: {
    width: 192,
    height: 192,
    borderRadius: 96,
  },
  placeholderPhoto: {
    width: 192,
    height: 192,
    borderRadius: 96,
    backgroundColor: '#dbeafe',
    alignItems: 'center',
    justifyContent: 'center',
  },
  name: {
    fontSize: 30,
    fontWeight: 'bold',
    color: '#1f2937',
    marginTop: 24,
  },
  phone: {
    fontSize: 20,
    color: '#6b7280',
    marginTop: 8,
  },
  notFoundText: {
    color: '#6b7280',
    fontSize: 18,
  },
  actions: {
    paddingHorizontal: 16,
    paddingBottom: 32,
  },
  callButton: {
    backgroundColor: '#10b981',
    paddingVertical: 16,
    borderRadius: 12,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 16,
  },
  callButtonText: {
    color: 'white',
    fontWeight: 'bold',
    fontSize: 18,
    marginLeft: 8,
  },
  deleteButton: {
    backgroundColor: '#ef4444',
    paddingVertical: 16,
    borderRadius: 12,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
  },
  deleteButtonText: {
    color: 'white',
    fontWeight: 'bold',
    fontSize: 18,
    marginLeft: 8,
  },
});
