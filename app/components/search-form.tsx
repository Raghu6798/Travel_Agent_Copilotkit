"use client"

import type React from "react"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Search, Plus, X } from "lucide-react"

interface SearchFormProps {
  onSearch: (queries: string[]) => void
  loading: boolean
}

export function SearchForm({ onSearch, loading }: SearchFormProps) {
  const [queries, setQueries] = useState<string[]>([""])

  const addQuery = () => {
    setQueries([...queries, ""])
  }

  const removeQuery = (index: number) => {
    if (queries.length > 1) {
      setQueries(queries.filter((_, i) => i !== index))
    }
  }

  const updateQuery = (index: number, value: string) => {
    const newQueries = [...queries]
    newQueries[index] = value
    setQueries(newQueries)
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    const validQueries = queries.filter((q) => q.trim() !== "")
    if (validQueries.length > 0) {
      onSearch(validQueries)
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Search className="h-5 w-5" />
          Search Places
        </CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          {queries.map((query, index) => (
            <div key={index} className="flex gap-2">
              <Input
                placeholder={`Search for place ${index + 1}...`}
                value={query}
                onChange={(e) => updateQuery(index, e.target.value)}
                className="flex-1"
              />
              {queries.length > 1 && (
                <Button type="button" variant="outline" size="icon" onClick={() => removeQuery(index)}>
                  <X className="h-4 w-4" />
                </Button>
              )}
            </div>
          ))}

          <div className="flex gap-2">
            <Button type="button" variant="outline" onClick={addQuery} className="flex-1 bg-transparent">
              <Plus className="h-4 w-4 mr-2" />
              Add Another Search
            </Button>
            <Button type="submit" disabled={loading} className="flex-1">
              {loading ? "Searching..." : "Search"}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  )
}
